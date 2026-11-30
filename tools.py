# tools.py
# Author: Sultan Ali

import database


class SpokewellTools:
    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        return [
            self.look_up_repair,
            self.check_part,
            self.request_pickup_change,
            self.check_request,
        ]

    def look_up_repair(self, ticket_id):
        """Look up the status of a bike repair.

        Args:
            ticket_id: The repair ticket ID, like R200.
        """
        for word in ticket_id.upper().split():
            repair = database.find_repair(self.db_file, word.strip("?.!,"))
            if repair is not None:
                return (
                    f"Repair {repair['ticket_id']} is {repair['status']}. "
                    f"Pickup date: {repair['pickup_date']}."
                )
        return "Repair not found."

    def check_part(self, item):
        """Check the stock and price of a bike part.

        Args:
            item: The part name, like brake pads.
        """
        for name in database.part_names(self.db_file):
            if name in item.lower():
                part = database.find_part(self.db_file, name)
                return (
                    f"We have {part['stock']} of the {name} "
                    f"in stock, at ${part['price']:.2f}."
                )
        return "That part was not found."

    def request_pickup_change(self, ticket_id, new_value):
        """Request a new pickup date for staff approval.

        Args:
            ticket_id: The repair ticket ID.
            new_value: The requested pickup date.
        """
        ticket_id = ticket_id.upper()
        if database.find_repair(self.db_file, ticket_id) is None:
            return "Repair not found."

        number = database.add_change_request(self.db_file, ticket_id, new_value)
        return (
            f"Request {number} was sent to staff. The pickup date has not changed yet."
        )

    def check_request(self, number):
        """Check the status of a pickup change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        ticket_id = request["ticket_id"]

        if request["status"] == "waiting":
            return f"Request {number} for repair {ticket_id} is waiting for staff."

        return f"Request {number} for repair {ticket_id} was {request['status']}."

    def run(self, name, arguments, history):
        if name == "look_up_repair":
            ticket_id = self.clean(arguments, "ticket_id")

            if ticket_id == "":
                return "The ticket ID is missing. Ask the customer for it."

            if not self.customer_said(history, ticket_id):
                return "The customer has not given that ticket ID."

            return self.look_up_repair(ticket_id)

        if name == "check_part":
            item = self.clean(arguments, "item")

            if item == "":
                return "The part is missing. Ask the customer which part."

            return self.check_part(item)

        if name == "request_pickup_change":
            ticket_id = self.clean(arguments, "ticket_id")
            new_value = self.clean(arguments, "new_value")

            if ticket_id == "" or new_value == "":
                return "The ticket ID and new pickup date are both needed."

            if not self.customer_said(history, ticket_id):
                return "The customer has not given that ticket ID."

            if not self.customer_said(history, new_value):
                return "The customer has not given that pickup date."

            return self.request_pickup_change(ticket_id, new_value)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing."

            if not self.customer_said(history, number):
                return "The customer has not given that request number."

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
