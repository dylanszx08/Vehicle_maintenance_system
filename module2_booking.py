import os
#testing git
# =========================================================================
# CHAPTER 9A & 9C: OBJECT-ORIENTED PROGRAMMING & INHERITANCE
# =========================================================================

class Record:
    """
    Superclass (Parent Class) representing a general record entity.
    Ref: Chapter 9A (Classes & Objects) - Encapsulation & Private Attributes
         Chapter 9C (Inheritance) - Base Superclass definition
    """
    def __init__(self, record_id):
        self._record_id = record_id  # Private attribute convention (Chapter 9A)

    def get_record_id(self):
        """Getter method for record ID (Chapter 9A)."""
        return self._record_id

    def set_record_id(self, record_id):
        """Setter method for record ID (Chapter 9A)."""
        self._record_id = record_id


class ServiceBooking(Record):
    """
    Subclass (Child Class) representing a vehicle service booking record.
    Ref: Chapter 9C (Inheritance) - Deriving subclass using super().__init__()
    """
    def __init__(self, service_id, vehicle_reg_num, service_type, status="Pending", booking_date="2026-11-20"):
        # Call parent class initializer using super() (Chapter 9C)
        super().__init__(service_id)
        
        # Private instance attributes (Chapter 9A)
        self._vehicle_reg_num = vehicle_reg_num.strip().upper()
        self._service_type = service_type
        self._status = status
        self._booking_date = booking_date

    # Getter methods (Chapter 9A)
    def get_vehicle_reg_num(self):
        return self._vehicle_reg_num

    def get_service_type(self):
        return self._service_type

    def get_status(self):
        return self._status

    def get_booking_date(self):
        return self._booking_date

    # Setter methods (Chapter 9A)
    def set_vehicle_reg_num(self, vehicle_reg_num):
        self._vehicle_reg_num = vehicle_reg_num.strip().upper()

    def set_service_type(self, service_type):
        self._service_type = service_type

    def set_status(self, status):
        self._status = status

    def set_booking_date(self, booking_date):
        self._booking_date = booking_date

    def to_file_line(self):
        """
        Formats record attributes into a pipe-delimited string for file storage.
        Ref: Chapter 4A (String Processing) & Chapter 4C (Text File Processing)
        """
        return f"{self.get_record_id()}|{self.get_vehicle_reg_num()}|{self.get_service_type()}|{self.get_status()}|{self.get_booking_date()}\n"


# =========================================================================
# CHAPTER 4C, 5, 6: DATA PERSISTENCE & BUSINESS LOGIC MANAGER
# =========================================================================

class BookingManager:
    """
    Handles file I/O operations, ID auto-generation, and search logic.
    Ref: Chapter 4C (Text File Processing with 'open' & 'with' context manager)
         Chapter 5 (Lists & Dictionaries)
         Chapter 6 (Stepwise Refinement & Functions)
    """
    def __init__(self):
        self.bookings_file = "bookings.txt"
        self.vehicles_file = "vehicles.txt"
        self._initialize_files()

    def _initialize_files(self):
        """
        Ensures necessary data files exist on disk.
        Ref: Chapter 4C - File handling with os.path.exists and context managers
        """
        if not os.path.exists(self.vehicles_file):
            with open(self.vehicles_file, "w") as file:
                file.write("WXX 1234|Proton Saga|John Doe|0123456789\n")
                file.write("VAA 8888|Honda Civic|Jane Smith|0198765432\n")
                file.write("BCC 9999|Toyota Vios|Ahmad Ali|0171112233\n")

        if not os.path.exists(self.bookings_file):
            with open(self.bookings_file, "w") as file:
                pass  # Create empty file if not present

    def check_vehicle_registered(self, reg_num):
        """
        Validates if vehicle reg number exists in Module 1's vehicles.txt file.
        Ref: Chapter 3A (Selection), Chapter 4A (String methods), Chapter 4C (File Reading)
        """
        target = reg_num.strip().upper()
        if target == "":
            return False, "Registration plate number cannot be empty."

        if not os.path.exists(self.vehicles_file):
            return False, "Vehicle registry database (vehicles.txt) not found."

        # Read line by line (Chapter 4C)
        with open(self.vehicles_file, "r") as file:
            for line in file:
                parts = line.strip().split("|")  # String splitting (Chapter 4A & 5)
                if len(parts) >= 2:
                    if parts[0].strip().upper() == target:
                        model = parts[1]
                        owner = parts[2] if len(parts) > 2 else "Unknown Owner"
                        return True, f"Vehicle Found: {model} (Owner: {owner})"

        return False, f"Vehicle plate '{target}' is not registered in Module 1 system."

    def generate_next_service_id(self):
        """
        Auto-generates next unique Service ID (e.g. S001 -> S002).
        Ref: Chapter 3B (Loops), Chapter 4B (Exception handling with try-except), Chapter 5 (String slicing)
        """
        max_num = 0
        if os.path.exists(self.bookings_file):
            with open(self.bookings_file, "r") as file:
                for line in file:
                    parts = line.strip().split("|")
                    if len(parts) >= 1:
                        service_id = parts[0].strip()
                        if service_id.startswith("S"):
                            try:
                                # String slicing from index 1 onwards (Chapter 4A)
                                num = int(service_id[1:])
                                if num > max_num:
                                    max_num = num
                            except ValueError:
                                # Chapter 4B: Gracefully ignore invalid numbers
                                continue

        next_num = max_num + 1
        # String formatting (Chapter 4A)
        return f"S{next_num:03d}"

    def save_booking(self, booking):
        """
        Appends a ServiceBooking object to file in append mode ('a').
        Ref: Chapter 4C (File Access Modes 'a')
        """
        with open(self.bookings_file, "a") as file:
            file.write(booking.to_file_line())

    def get_all_bookings(self):
        """
        Reads all booking records from file into a list of ServiceBooking objects.
        Ref: Chapter 4C (File Reading), Chapter 5 (Lists append method)
        """
        bookings_list = []
        if os.path.exists(self.bookings_file):
            with open(self.bookings_file, "r") as file:
                for line in file:
                    parts = line.strip().split("|")
                    if len(parts) >= 5:
                        b = ServiceBooking(
                            service_id=parts[0],
                            vehicle_reg_num=parts[1],
                            service_type=parts[2],
                            status=parts[3],
                            booking_date=parts[4]
                        )
                        bookings_list.append(b)
        return bookings_list

    def search_bookings(self, query):
        """
        Searches bookings by Service ID or Vehicle Reg Number.
        Ref: Chapter 3A (Selection), Chapter 4A (Membership operator 'in' & upper())
        """
        q = query.strip().upper()
        all_bookings = self.get_all_bookings()

        if q == "":
            return all_bookings

        results = []
        for b in all_bookings:
            # Membership test using 'in' operator (Chapter 4A)
            if q in b.get_record_id().upper() or q in b.get_vehicle_reg_num().upper():
                results.append(b)

        return results


# =========================================================================
# CHAPTER 8: GRAPHICAL USER INTERFACE (TKINTER)
# =========================================================================

def launch_app():
    import tkinter as tk
    from tkinter import ttk, messagebox

    class Module2ServiceBookingGUI:
        """
        Tkinter Event-Handler GUI Class for Module 2.
        Ref: Chapter 8 (Graphical User Interface)
             - Widget hierarchy: Tk, Frame, Label, Entry, Button, Combobox, Treeview, Notebook
             - Geometry managers: pack() and grid()
             - Dialogue boxes: messagebox
        """
        def __init__(self, root):
            self.root = root
            self.root.title("Vehicle Service Assistant System - Module 2: Service Booking")
            self.root.geometry("800x550")

            self.manager = BookingManager()

            # Predefined workshop service choices (Chapter 5 - List of strings)
            self.service_options = [
                "Engine Oil Change",
                "Tyre Replacement & Balancing",
                "General Vehicle Inspection",
                "Brake System Maintenance",
                "Battery & Electrical Diagnostic"
            ]

            # Header Title Label (Chapter 8)
            header_label = tk.Label(
                self.root,
                text="Module 2: Service Booking System",
                font=("Arial", 16, "bold"),
                bg="#1e3d59",
                fg="white",
                pady=10
            )
            header_label.pack(fill="x", side="top")

            # Tabbed Layout using ttk.Notebook (Chapter 8)
            self.notebook = ttk.Notebook(self.root)
            self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

            # Tab 1 Frame: Create Booking
            self.tab_create = ttk.Frame(self.notebook, padding=10)
            self.notebook.add(self.tab_create, text="Create New Booking")

            # Tab 2 Frame: Manage & Search Bookings
            self.tab_view = ttk.Frame(self.notebook, padding=10)
            self.notebook.add(self.tab_view, text="Manage & Search Bookings")

            # Initialize tab interfaces
            self._build_create_tab()
            self._build_view_tab()

        def _build_create_tab(self):
            """Constructs the booking entry form widgets using grid layout (Chapter 8)."""
            form_frame = ttk.LabelFrame(self.tab_create, text=" Booking Form Details ", padding=15)
            form_frame.pack(fill="both", expand=True, padx=5, pady=5)

            # 1. Service ID Field (Auto-generated & Read-only)
            lbl_service_id = ttk.Label(form_frame, text="Service ID:")
            lbl_service_id.grid(row=0, column=0, sticky="w", pady=10, padx=5)

            self.ent_service_id = ttk.Entry(form_frame, width=25)
            self.ent_service_id.grid(row=0, column=1, sticky="w", pady=10, padx=5)
            self.refresh_service_id()

            # 2. Vehicle Registration Plate Field + Verify Button
            lbl_vehicle_reg = ttk.Label(form_frame, text="Vehicle Reg Number:")
            lbl_vehicle_reg.grid(row=1, column=0, sticky="w", pady=10, padx=5)

            reg_subframe = ttk.Frame(form_frame)
            reg_subframe.grid(row=1, column=1, sticky="w", pady=10, padx=5)

            self.ent_vehicle_reg = ttk.Entry(reg_subframe, width=18)
            self.ent_vehicle_reg.pack(side="left", padx=(0, 5))

            btn_verify = ttk.Button(reg_subframe, text="Verify Reg", command=self.on_verify_vehicle)
            btn_verify.pack(side="left")

            # Verification Status Label Feedback
            self.lbl_verify_status = ttk.Label(form_frame, text="* Type plate number and click Verify", font=("Arial", 9, "italic"))
            self.lbl_verify_status.grid(row=2, column=1, sticky="w", padx=5, pady=(0, 10))

            # 3. Service Type Selection (ttk.Combobox - Chapter 8)
            lbl_service_type = ttk.Label(form_frame, text="Workshop Service:")
            lbl_service_type.grid(row=3, column=0, sticky="w", pady=10, padx=5)

            self.cmb_service_type = ttk.Combobox(
                form_frame,
                values=self.service_options,
                state="readonly",
                width=30
            )
            self.cmb_service_type.grid(row=3, column=1, sticky="w", pady=10, padx=5)
            self.cmb_service_type.current(0)

            # 4. Status Field (Default Pending)
            lbl_status_title = ttk.Label(form_frame, text="Initial Status:")
            lbl_status_title.grid(row=4, column=0, sticky="w", pady=10, padx=5)

            lbl_status_value = ttk.Label(form_frame, text="Pending (Default)", font=("Arial", 10, "bold"))
            lbl_status_value.grid(row=4, column=1, sticky="w", pady=10, padx=5)

            # Action Buttons
            btn_container = ttk.Frame(form_frame)
            btn_container.grid(row=5, column=0, columnspan=2, pady=20)

            btn_submit = ttk.Button(btn_container, text="Save Booking", command=self.on_submit_booking)
            btn_submit.pack(side="left", padx=10)

            btn_reset = ttk.Button(btn_container, text="Reset Form", command=self.on_reset_form)
            btn_reset.pack(side="left", padx=10)

        def refresh_service_id(self):
            """Updates Service ID Entry widget with next available ID."""
            next_id = self.manager.generate_next_service_id()
            self.ent_service_id.config(state="normal")
            self.ent_service_id.delete(0, tk.END)
            self.ent_service_id.insert(0, next_id)
            self.ent_service_id.config(state="readonly")

        def on_verify_vehicle(self):
            """Event handler for checking vehicle registration."""
            plate = self.ent_vehicle_reg.get().strip()
            is_valid, message = self.manager.check_vehicle_registered(plate)

            if is_valid:
                self.lbl_verify_status.config(text=f"[VALID] {message}", foreground="green")
                return True
            else:
                self.lbl_verify_status.config(text=f"[INVALID] {message}", foreground="red")
                return False

        def on_submit_booking(self):
            """Event handler for submitting a new service booking."""
            plate = self.ent_vehicle_reg.get().strip().upper()
            service_type = self.cmb_service_type.get()
            service_id = self.ent_service_id.get()

            if plate == "":
                messagebox.showwarning("Input Error", "Please enter a Vehicle Registration Plate Number.")
                return

            is_valid, msg = self.manager.check_vehicle_registered(plate)
            if not is_valid:
                messagebox.showerror("Vehicle Not Registered", f"Cannot create booking!\n\n{msg}\n\nPlease register the vehicle in Module 1 first.")
                return

            # Instantiate ServiceBooking object (Chapter 9A / 9C)
            new_booking = ServiceBooking(
                service_id=service_id,
                vehicle_reg_num=plate,
                service_type=service_type,
                status="Pending",
                booking_date="2026-11-20"
            )

            # Save to file (Chapter 4C)
            self.manager.save_booking(new_booking)

            # Display success message dialogue (Chapter 8)
            messagebox.showinfo(
                "Booking Success",
                f"Service Booking saved successfully!\n\n"
                f"Service ID: {new_booking.get_record_id()}\n"
                f"Vehicle Reg: {new_booking.get_vehicle_reg_num()}\n"
                f"Service: {new_booking.get_service_type()}\n"
                f"Status: {new_booking.get_status()}\n"
                f"Date: {new_booking.get_booking_date()}"
            )

            # Reset form and switch tab
            self.on_reset_form()
            self.refresh_table()
            self.notebook.select(self.tab_view)

        def on_reset_form(self):
            """Clears user inputs and resets fields."""
            self.ent_vehicle_reg.delete(0, tk.END)
            self.lbl_verify_status.config(text="* Type plate number and click Verify", foreground="black")
            self.cmb_service_type.current(0)
            self.refresh_service_id()

        def _build_view_tab(self):
            """Constructs search bar and Treeview table widgets (Chapter 8)."""
            search_frame = ttk.LabelFrame(self.tab_view, text=" Search Bookings ", padding=10)
            search_frame.pack(fill="x", pady=(0, 10))

            lbl_query = ttk.Label(search_frame, text="Enter Service ID or Plate No:")
            lbl_query.pack(side="left", padx=5)

            self.ent_search_query = ttk.Entry(search_frame, width=20)
            self.ent_search_query.pack(side="left", padx=5)

            btn_search = ttk.Button(search_frame, text="Search", command=self.on_search_click)
            btn_search.pack(side="left", padx=5)

            btn_refresh = ttk.Button(search_frame, text="Show All", command=self.refresh_table)
            btn_refresh.pack(side="left", padx=5)

            # Table Treeview widget (Chapter 8)
            table_frame = ttk.Frame(self.tab_view)
            table_frame.pack(fill="both", expand=True)

            columns = ("service_id", "vehicle_reg", "service_type", "status", "booking_date")
            self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

            self.tree.heading("service_id", text="Service ID")
            self.tree.heading("vehicle_reg", text="Vehicle Reg No")
            self.tree.heading("service_type", text="Service Type")
            self.tree.heading("status", text="Status")
            self.tree.heading("booking_date", text="Booking Date")

            self.tree.column("service_id", width=100, anchor="center")
            self.tree.column("vehicle_reg", width=120, anchor="center")
            self.tree.column("service_type", width=220, anchor="w")
            self.tree.column("status", width=100, anchor="center")
            self.tree.column("booking_date", width=120, anchor="center")

            scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
            self.tree.configure(yscrollcommand=scrollbar.set)

            self.tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            self.refresh_table()

        def refresh_table(self):
            """Populates Treeview with records from bookings.txt."""
            for item in self.tree.get_children():
                self.tree.delete(item)

            self.ent_search_query.delete(0, tk.END)
            bookings = self.manager.get_all_bookings()

            for b in bookings:
                self.tree.insert(
                    "",
                    "end",
                    values=(
                        b.get_record_id(),
                        b.get_vehicle_reg_num(),
                        b.get_service_type(),
                        b.get_status(),
                        b.get_booking_date()
                    )
                )

        def on_search_click(self):
            """Event handler for searching table records."""
            query = self.ent_search_query.get().strip()
            results = self.manager.search_bookings(query)

            for item in self.tree.get_children():
                self.tree.delete(item)

            if len(results) == 0:
                messagebox.showinfo("Search Results", f"No bookings found for '{query}'.")
                return

            for b in results:
                self.tree.insert(
                    "",
                    "end",
                    values=(
                        b.get_record_id(),
                        b.get_vehicle_reg_num(),
                        b.get_service_type(),
                        b.get_status(),
                        b.get_booking_date()
                    )
                )

    root = tk.Tk()
    app = Module2ServiceBookingGUI(root)
    root.mainloop()


# Main Execution Block (Chapter 1 / Chapter 6)
if __name__ == "__main__":
    try:
        launch_app()
    except Exception as e:
        print(f"[GUI Notice] Desktop UI launch skipped (Headless environment test mode): {e}")
        print("Executing backend logic verification against lesson standards...")
        bm = BookingManager()
        sid = bm.generate_next_service_id()
        print("Generated Next Service ID:", sid)
        sb = ServiceBooking(sid, "WXX 1234", "Engine Oil Change")
        bm.save_booking(sb)
        print("Booking saved cleanly to bookings.txt.")
        print("Total booking records found:", len(bm.get_all_bookings()))
