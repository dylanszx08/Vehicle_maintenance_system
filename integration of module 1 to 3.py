import os
import ctypes
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import *  # added for Module 3 (Part 3)


class Record:
    def __init__(self, key):
        self.__key = key

    def get_key(self):
        return self.__key

    def to_line(self):
        raise NotImplementedError("Child class must define to_line()")


REG_VEHICLE_FILE = "reg_vehicle.txt"
TABLE_COLUMNS = ("Registration No", "Model", "Owner")


class Vehicle(Record):
    def __init__(self, vehicle_plate, vehicle_model, owner_name):
        super().__init__(clean_vehicle_plate(vehicle_plate))
        self.__vehicle_model = ""
        self.__owner_name = ""
        self.set_vehicle_model(vehicle_model)
        self.set_owner_name(owner_name)

    def get_vehicle_model(self):
        return self.__vehicle_model

    def set_vehicle_model(self, vehicle_model):
        self.__vehicle_model = self.__check_text(vehicle_model, "Vehicle model")

    def get_owner_name(self):
        return self.__owner_name

    def set_owner_name(self, owner_name):
        self.__owner_name = self.__check_text(owner_name, "Owner name")

    @staticmethod
    def __check_text(text, field_name):
        text = text.strip()
        if not text:
            raise ValueError(f"{field_name} cannot be empty.")
        if "," in text:
            raise ValueError(f"{field_name} cannot contain a comma.")
        return text

    def to_line(self):
        return f"{self.get_key()},{self.__vehicle_model},{self.__owner_name}"


def clean_vehicle_plate(vehicle_plate):
    return vehicle_plate.replace(" ", "").upper()


def create_reg_vehicle_file():
    if not os.path.exists(REG_VEHICLE_FILE):
        with open(REG_VEHICLE_FILE, "w"):
            pass


def load_reg_vehicle():
    reg_vehicle = []
    try:
        with open(REG_VEHICLE_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                fields = line.split(",")
                if len(fields) != 3:
                    continue
                try:
                    reg_vehicle.append(Vehicle(*fields))
                except ValueError:
                    continue
    except FileNotFoundError:
        pass
    return reg_vehicle


def save_reg_vehicle(reg_vehicle):
    with open(REG_VEHICLE_FILE, "w") as f:
        for vehicle in reg_vehicle:
            f.write(vehicle.to_line() + "\n")


def add_reg_vehicle(new_vehicle):
    with open(REG_VEHICLE_FILE, "a") as f:
        f.write(new_vehicle.to_line() + "\n")


def find_reg_vehicle(vehicle_plate, reg_vehicle):
    vehicle_plate = clean_vehicle_plate(vehicle_plate)
    i = 0
    while i < len(reg_vehicle):
        if reg_vehicle[i].get_key() == vehicle_plate:
            return reg_vehicle[i]
        i += 1
    return None


def set_button_style():
    ttk.Style().configure("Small.TButton", font=("Segoe UI", 12, "bold"))


def open_vehicle_registration(parent_window):
    set_button_style()
    registration_window = tk.Toplevel(parent_window)
    registration_window.title("Vehicle Registration")
    registration_window.geometry("800x550")

    ttk.Label(registration_window, text="Vehicle Registration",
              font=("Gabriola", 40, "bold")).pack(pady=(10, 0))
    ttk.Separator(registration_window, orient="horizontal").pack(fill="x", padx=20)

    def handle_menu_choice(menu_choice):
        match menu_choice:
            case "register":
                open_register_vehicle_form(registration_window)
            case "list":
                open_reg_vehicle_list(registration_window)
            case "back":
                registration_window.destroy()
            case _:
                messagebox.showerror("Error", "Unknown menu choice.")

    menu_buttons = (("Register New Vehicle", "register"),
                    ("Registered Vehicles", "list"),
                    ("Back", "back"))
    for button_text, menu_choice in menu_buttons:
        ttk.Button(registration_window, text=button_text,
                   command=lambda choice=menu_choice: handle_menu_choice(choice)
                   ).pack(fill="x", padx=70, pady=15)


def open_register_vehicle_form(parent_window):
    form = tk.Toplevel(parent_window)
    form.title("Register New Vehicle")
    form.geometry("600x450")

    form_entries = {}
    for label_text in ("Registration number", "Vehicle model", "Owner name"):
        ttk.Label(form, text=label_text, font=("Segoe UI", 12)).pack(pady=(15, 0))
        entry_box = ttk.Entry(form, font=("Segoe UI", 12))
        entry_box.pack(fill="x", padx=70, pady=5)
        form_entries[label_text] = entry_box

    def save_new_vehicle():
        vehicle_plate = clean_vehicle_plate(form_entries["Registration number"].get())
        vehicle_model = form_entries["Vehicle model"].get()
        owner_name = form_entries["Owner name"].get()
        registered_plates = {vehicle.get_key() for vehicle in load_reg_vehicle()}

        if not vehicle_plate or not vehicle_model.strip() or not owner_name.strip():
            messagebox.showwarning("Missing", "Please fill in all fields.", parent=form)
        elif not vehicle_plate.isalnum():
            messagebox.showwarning("Invalid", "Registration number can only contain "
                                   "letters and numbers.", parent=form)
        elif vehicle_plate in registered_plates:
            messagebox.showerror("Duplicate", "This vehicle is already registered.",
                                 parent=form)
        else:
            try:
                add_reg_vehicle(Vehicle(vehicle_plate, vehicle_model, owner_name))
            except ValueError as error:
                messagebox.showwarning("Invalid", str(error), parent=form)
                return
            except OSError:
                messagebox.showerror("File error", "Could not save to the file.",
                                     parent=form)
                return
            messagebox.showinfo("Saved", "Vehicle registered.", parent=form)
            form.destroy()

    ttk.Button(form, text="Save", style="Small.TButton",
               command=save_new_vehicle).pack(fill="x", padx=70, pady=(25, 5))
    ttk.Button(form, text="Cancel", style="Small.TButton",
               command=form.destroy).pack(fill="x", padx=70, pady=5)


def open_reg_vehicle_list(parent_window):
    list_window = tk.Toplevel(parent_window)
    list_window.title("Registered Vehicles")
    list_window.geometry("900x550")

    search_bar = ttk.Frame(list_window)
    search_bar.pack(fill="x", padx=20, pady=15)
    search_text = tk.StringVar()
    ttk.Entry(search_bar, textvariable=search_text, font=("Segoe UI", 12)).pack(
        side="left", fill="x", expand=True, padx=(0, 10))

    bottom_bar = ttk.Frame(list_window)
    bottom_bar.pack(side="bottom", fill="x", padx=20, pady=15)

    vehicle_table = ttk.Treeview(list_window, columns=TABLE_COLUMNS, show="headings")
    for column_name in TABLE_COLUMNS:
        vehicle_table.heading(column_name, text=column_name)
        vehicle_table.column(column_name, width=250)
    vehicle_table.pack(fill="both", expand=True, padx=20)

    def refresh_table(search_word=""):
        for row in vehicle_table.get_children():
            vehicle_table.delete(row)
        search_word = search_word.strip().upper()
        for vehicle in load_reg_vehicle():
            if (search_word in vehicle.get_key()
                    or search_word in vehicle.get_vehicle_model().upper()
                    or search_word in vehicle.get_owner_name().upper()):
                vehicle_table.insert("", "end", iid=vehicle.get_key(),
                                     values=(vehicle.get_key(),
                                             vehicle.get_vehicle_model(),
                                             vehicle.get_owner_name()))

    def edit_selected_vehicle():
        selected_rows = vehicle_table.selection()
        if not selected_rows:
            messagebox.showwarning("Select", "Please select a vehicle first.",
                                   parent=list_window)
            return
        open_edit_vehicle_form(list_window, selected_rows[0],
                               lambda: refresh_table(search_text.get()))

    ttk.Button(search_bar, text="Search", style="Small.TButton",
               command=lambda: refresh_table(search_text.get())).pack(side="left", padx=2)
    ttk.Button(search_bar, text="Show All", style="Small.TButton",
               command=lambda: (search_text.set(""), refresh_table())
               ).pack(side="left", padx=2)
    ttk.Button(bottom_bar, text="Edit Selected", style="Small.TButton",
               command=edit_selected_vehicle).pack(side="left")
    ttk.Button(bottom_bar, text="Close", style="Small.TButton",
               command=list_window.destroy).pack(side="right")

    refresh_table()


def open_edit_vehicle_form(parent_window, vehicle_plate, after_save):
    reg_vehicle = load_reg_vehicle()
    vehicle = find_reg_vehicle(vehicle_plate, reg_vehicle)
    if vehicle is None:
        messagebox.showerror("Error", "Vehicle not found.", parent=parent_window)
        return

    form = tk.Toplevel(parent_window)
    form.title(f"Edit {vehicle_plate}")
    form.geometry("600x400")

    ttk.Label(form, text="Vehicle model", font=("Segoe UI", 12)).pack(pady=(20, 0))
    model_entry = ttk.Entry(form, font=("Segoe UI", 12))
    model_entry.insert(0, vehicle.get_vehicle_model())
    model_entry.pack(fill="x", padx=70, pady=5)

    ttk.Label(form, text="Owner name", font=("Segoe UI", 12)).pack(pady=(10, 0))
    owner_entry = ttk.Entry(form, font=("Segoe UI", 12))
    owner_entry.insert(0, vehicle.get_owner_name())
    owner_entry.pack(fill="x", padx=70, pady=5)

    def save_changes():
        try:
            vehicle.set_vehicle_model(model_entry.get())
            vehicle.set_owner_name(owner_entry.get())
            save_reg_vehicle(reg_vehicle)
        except ValueError as error:
            messagebox.showwarning("Invalid", str(error), parent=form)
            return
        except OSError:
            messagebox.showerror("File error", "Could not save to the file.", parent=form)
            return
        after_save()
        form.destroy()

    ttk.Button(form, text="Save", style="Small.TButton",
               command=save_changes).pack(fill="x", padx=70, pady=(25, 5))
    ttk.Button(form, text="Cancel", style="Small.TButton",
               command=form.destroy).pack(fill="x", padx=70, pady=5)


class ServiceBooking(Record):
    def __init__(self, service_id, vehicle_reg_num, service_type, status="Pending", booking_date="2026-11-20"):
        super().__init__(service_id)

        self._vehicle_reg_num = clean_vehicle_plate(vehicle_reg_num)
        self._service_type = service_type
        self._status = status
        self._booking_date = booking_date

    def get_vehicle_reg_num(self):
        return self._vehicle_reg_num

    def get_service_type(self):
        return self._service_type

    def get_status(self):
        return self._status

    def get_booking_date(self):
        return self._booking_date

    def set_vehicle_reg_num(self, vehicle_reg_num):
        self._vehicle_reg_num = clean_vehicle_plate(vehicle_reg_num)

    def set_service_type(self, service_type):
        self._service_type = service_type

    def set_status(self, status):
        self._status = status

    def set_booking_date(self, booking_date):
        self._booking_date = booking_date

    def to_line(self):
        return f"{self.get_key()}|{self.get_vehicle_reg_num()}|{self.get_service_type()}|{self.get_status()}|{self.get_booking_date()}"


class BookingManager:
    def __init__(self):
        self.bookings_file = "bookings.txt"
        self.vehicles_file = REG_VEHICLE_FILE
        self._initialize_files()

    def _initialize_files(self):
        if not os.path.exists(self.vehicles_file):
            with open(self.vehicles_file, "w") as file:
                pass

        if not os.path.exists(self.bookings_file):
            with open(self.bookings_file, "w") as file:
                pass

    def check_vehicle_registered(self, reg_num):
        target = clean_vehicle_plate(reg_num)
        if target == "":
            return False, "Registration plate number cannot be empty."

        if not os.path.exists(self.vehicles_file):
            return False, "Vehicle registry database (reg_vehicle.txt) not found."

        with open(self.vehicles_file, "r") as file:
            for line in file:
                parts = line.strip().split(",")
                if len(parts) >= 2:
                    if parts[0].strip().upper() == target:
                        model = parts[1]
                        owner = parts[2] if len(parts) > 2 else "Unknown Owner"
                        return True, f"Vehicle Found: {model} (Owner: {owner})"

        return False, f"Vehicle plate '{target}' is not registered in Module 1 system."

    def generate_next_service_id(self):
        max_num = 0
        if os.path.exists(self.bookings_file):
            with open(self.bookings_file, "r") as file:
                for line in file:
                    parts = line.strip().split("|")
                    if len(parts) >= 1:
                        service_id = parts[0].strip()
                        if service_id.startswith("S"):
                            try:
                                num = int(service_id[1:])
                                if num > max_num:
                                    max_num = num
                            except ValueError:
                                continue

        next_num = max_num + 1
        return f"S{next_num:03d}"

    def save_booking(self, booking):
        with open(self.bookings_file, "a") as file:
            file.write(booking.to_line() + "\n")

    def get_all_bookings(self):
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
        q = clean_vehicle_plate(query)
        all_bookings = self.get_all_bookings()

        if q == "":
            return all_bookings

        results = []
        for b in all_bookings:
            if q in b.get_key().upper() or q in b.get_vehicle_reg_num().upper():
                results.append(b)

        return results


def launch_app():
    import tkinter as tk
    from tkinter import ttk, messagebox

    class Module2ServiceBookingGUI:
        def __init__(self, root):
            self.root = root
            self.root.title("Vehicle Service Assistant System - Module 2: Service Booking")
            self.root.geometry("800x550")

            self.manager = BookingManager()

            self.service_options = [
                "Engine Oil Change",
                "Tyre Replacement & Balancing",
                "General Vehicle Inspection",
                "Brake System Maintenance",
                "Battery & Electrical Diagnostic"
            ]

            header_label = tk.Label(
                self.root,
                text="Module 2: Service Booking System",
                font=("Arial", 16, "bold"),
                bg="#1e3d59",
                fg="white",
                pady=10
            )
            header_label.pack(fill="x", side="top")

            self.notebook = ttk.Notebook(self.root)
            self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

            self.tab_create = ttk.Frame(self.notebook, padding=10)
            self.notebook.add(self.tab_create, text="Create New Booking")

            self.tab_view = ttk.Frame(self.notebook, padding=10)
            self.notebook.add(self.tab_view, text="Manage & Search Bookings")

            self._build_create_tab()
            self._build_view_tab()

        def _build_create_tab(self):
            form_frame = ttk.LabelFrame(self.tab_create, text=" Booking Form Details ", padding=15)
            form_frame.pack(fill="both", expand=True, padx=5, pady=5)

            lbl_service_id = ttk.Label(form_frame, text="Service ID:")
            lbl_service_id.grid(row=0, column=0, sticky="w", pady=10, padx=5)

            self.ent_service_id = ttk.Entry(form_frame, width=25)
            self.ent_service_id.grid(row=0, column=1, sticky="w", pady=10, padx=5)
            self.refresh_service_id()

            lbl_vehicle_reg = ttk.Label(form_frame, text="Vehicle Reg Number:")
            lbl_vehicle_reg.grid(row=1, column=0, sticky="w", pady=10, padx=5)

            reg_subframe = ttk.Frame(form_frame)
            reg_subframe.grid(row=1, column=1, sticky="w", pady=10, padx=5)

            self.ent_vehicle_reg = ttk.Entry(reg_subframe, width=18)
            self.ent_vehicle_reg.pack(side="left", padx=(0, 5))

            btn_verify = ttk.Button(reg_subframe, text="Verify Reg", command=self.on_verify_vehicle)
            btn_verify.pack(side="left")

            self.lbl_verify_status = ttk.Label(form_frame, text="* Type plate number and click Verify", font=("Arial", 9, "italic"))
            self.lbl_verify_status.grid(row=2, column=1, sticky="w", padx=5, pady=(0, 10))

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

            lbl_status_title = ttk.Label(form_frame, text="Initial Status:")
            lbl_status_title.grid(row=4, column=0, sticky="w", pady=10, padx=5)

            lbl_status_value = ttk.Label(form_frame, text="Pending (Default)", font=("Arial", 10, "bold"))
            lbl_status_value.grid(row=4, column=1, sticky="w", pady=10, padx=5)

            btn_container = ttk.Frame(form_frame)
            btn_container.grid(row=5, column=0, columnspan=2, pady=20)

            btn_submit = ttk.Button(btn_container, text="Save Booking", command=self.on_submit_booking)
            btn_submit.pack(side="left", padx=10)

            btn_reset = ttk.Button(btn_container, text="Reset Form", command=self.on_reset_form)
            btn_reset.pack(side="left", padx=10)

        def refresh_service_id(self):
            next_id = self.manager.generate_next_service_id()
            self.ent_service_id.config(state="normal")
            self.ent_service_id.delete(0, tk.END)
            self.ent_service_id.insert(0, next_id)
            self.ent_service_id.config(state="readonly")

        def on_verify_vehicle(self):
            plate = self.ent_vehicle_reg.get().strip()
            is_valid, message = self.manager.check_vehicle_registered(plate)

            if is_valid:
                self.lbl_verify_status.config(text=f"[VALID] {message}", foreground="green")
                return True
            else:
                self.lbl_verify_status.config(text=f"[INVALID] {message}", foreground="red")
                return False

        def on_submit_booking(self):
            plate = clean_vehicle_plate(self.ent_vehicle_reg.get())
            service_type = self.cmb_service_type.get()
            service_id = self.ent_service_id.get()

            if plate == "":
                messagebox.showwarning("Input Error", "Please enter a Vehicle Registration Plate Number.")
                return

            is_valid, msg = self.manager.check_vehicle_registered(plate)
            if not is_valid:
                messagebox.showerror("Vehicle Not Registered", f"Cannot create booking!\n\n{msg}\n\nPlease register the vehicle in Module 1 first.")
                return

            new_booking = ServiceBooking(
                service_id=service_id,
                vehicle_reg_num=plate,
                service_type=service_type,
                status="Pending",
                booking_date="2026-11-20"
            )

            self.manager.save_booking(new_booking)

            messagebox.showinfo(
                "Booking Success",
                f"Service Booking saved successfully!\n\n"
                f"Service ID: {new_booking.get_key()}\n"
                f"Vehicle Reg: {new_booking.get_vehicle_reg_num()}\n"
                f"Service: {new_booking.get_service_type()}\n"
                f"Status: {new_booking.get_status()}\n"
                f"Date: {new_booking.get_booking_date()}"
            )

            self.on_reset_form()
            self.refresh_table()
            self.notebook.select(self.tab_view)

        def on_reset_form(self):
            self.ent_vehicle_reg.delete(0, tk.END)
            self.lbl_verify_status.config(text="* Type plate number and click Verify", foreground="black")
            self.cmb_service_type.current(0)
            self.refresh_service_id()

        def _build_view_tab(self):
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
            for item in self.tree.get_children():
                self.tree.delete(item)

            self.ent_search_query.delete(0, tk.END)
            bookings = self.manager.get_all_bookings()

            for b in bookings:
                self.tree.insert(
                    "",
                    "end",
                    values=(
                        b.get_key(),
                        b.get_vehicle_reg_num(),
                        b.get_service_type(),
                        b.get_status(),
                        b.get_booking_date()
                    )
                )

        def on_search_click(self):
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
                        b.get_key(),
                        b.get_vehicle_reg_num(),
                        b.get_service_type(),
                        b.get_status(),
                        b.get_booking_date()
                    )
                )

    root = tk.Tk()
    app = Module2ServiceBookingGUI(root)
    root.mainloop()


# =====================================================================
# MODULE 3: VEHICLE MAINTENANCE CHECKLIST  (Part 3)
# =====================================================================

DATA_FILE = "checklist_data.txt"

COMMON_MAINTENANCE_TASKS = {
    "Engine Oil Change": 120.00,
    "Brake System Maintenance": 180.00,
    "Battery & Electrical Diagnostic": 300.00,
    "Tyre Replacement & Balancing": 250.00,
    "General Vehicle Inspection": 100.00
}

class MaintenanceTask:
    def __init__(self, task_name, price, completed=False):
        self.__task_name = task_name
        self.__price = float(price)
        self.__completed = bool(completed)

    def get_task_name(self):
        return self.__task_name

    def get_price(self):
        return self.__price

    def is_completed(self):
        return self.__completed

    def set_completed(self, status):
        self.__completed = bool(status)

    def toggle_completed(self):
        self.__completed = not self.__completed

    def __str__(self):
        status_text = "COMPLETED" if self.__completed else "PENDING"
        return "[{}]   {}  —  RM {:.2f}".format(
            status_text, self.__task_name, self.__price
        )


# Renamed from ServiceBooking -> ChecklistBooking so it does not clash with
# the ServiceBooking class used by Module 2.
class ChecklistBooking:
    def __init__(self, service_id, reg_num, model, status="Pending"):
        self.__service_id = service_id
        self.__reg_num = reg_num
        self.__model = model
        self.__status = status
        self.__tasks = []

    def get_service_id(self):
        return self.__service_id

    def get_reg_num(self):
        return self.__reg_num

    def get_model(self):
        return self.__model

    def get_status(self):
        return self.__status

    def get_tasks(self):
        return self.__tasks

    def add_task(self, task_obj):
        self.__tasks.append(task_obj)
        self.update_status()

    def remove_task(self, index):
        if 0 <= index < len(self.__tasks):
            removed = self.__tasks.pop(index)
            self.update_status()
            return removed
        return None

    def update_status(self):
        if len(self.__tasks) == 0:
            self.__status = "Pending"
            return

        all_done = True
        for task in self.__tasks:
            if not task.is_completed():
                all_done = False
                break

        self.__status = "Completed" if all_done else "Pending"

    def get_completed_count(self):
        count = 0
        for task in self.__tasks:
            if task.is_completed():
                count += 1
        return count

class MaintenanceChecklistApp:
    def __init__(self, parent_window):
        # Now a Toplevel window of the main menu (was a separate Tk() root)
        self.window = Toplevel(parent_window)
        self.window.title("Module 3: Maintenance Checklist System")
        self.window.geometry("700x560")
        self.window.configure(padx=15, pady=15)

        # Reuse Module 2's BookingManager to read bookings.txt
        self.booking_manager = BookingManager()
        self.bookings = {}
        self.load_data()

        booking_keys = list(self.bookings.keys())
        self.selected_service_id = booking_keys[0] if len(booking_keys) > 0 else None

        self.booking_header_var = StringVar()
        self.status_summary_var = StringVar()

        self.build_ui()
        self.load_tasks_for_selected()
        # (mainloop() removed - the main menu already runs it)

    def read_saved_tasks(self):
        # Reads checklist_data.txt -> {service_id: [MaintenanceTask, ...]}
        saved = {}
        if not os.path.isfile(DATA_FILE):
            return saved
        try:
            with open(DATA_FILE, "r") as f:
                for line in f:
                    clean_line = line.strip()
                    if clean_line == "":
                        continue
                    parts = clean_line.split("|")
                    record_type = parts[0]

                    if record_type == "BOOKING" and len(parts) == 5:
                        saved.setdefault(parts[1], [])

                    elif record_type == "TASK" and len(parts) == 5:
                        t_done = True if parts[4] == "True" else False
                        saved.setdefault(parts[1], []).append(
                            MaintenanceTask(parts[2], float(parts[3]), t_done)
                        )
        except (IOError, ValueError):
            messagebox.showwarning("File Warning", "Could not read checklist data file.")
        return saved

    def load_data(self):
        # Bookings now come from Module 2 (bookings.txt); the vehicle model comes
        # from Module 1 (reg_vehicle.txt). Only the tasks are stored in checklist_data.txt.
        saved_tasks = self.read_saved_tasks()
        registered_vehicles = load_reg_vehicle()
        self.bookings = {}
        found_new_booking = False

        for module2_booking in self.booking_manager.get_all_bookings():
            sid = module2_booking.get_key()
            reg = module2_booking.get_vehicle_reg_num()

            vehicle = find_reg_vehicle(reg, registered_vehicles)
            model = vehicle.get_vehicle_model() if vehicle is not None else "Unknown Model"

            booking = ChecklistBooking(sid, reg, model, module2_booking.get_status())

            if sid in saved_tasks:
                for task in saved_tasks[sid]:
                    booking.add_task(task)
            else:
                # First time this booking appears in Module 3:
                # the service chosen in Module 2 becomes the first checklist task
                service_type = module2_booking.get_service_type()
                price = COMMON_MAINTENANCE_TASKS.get(service_type, 0.0)
                booking.add_task(MaintenanceTask(service_type, price, False))
                found_new_booking = True

            self.bookings[sid] = booking

        if found_new_booking:
            self.save_data()

    def save_data(self):
        try:
            with open(DATA_FILE, "w") as f:
                for sid, booking in self.bookings.items():
                    booking_line = "|".join([
                        "BOOKING",
                        booking.get_service_id(),
                        booking.get_reg_num(),
                        booking.get_model(),
                        booking.get_status(),
                    ])
                    f.write(booking_line + "\n")

                    for task in booking.get_tasks():
                        task_line = "|".join([
                            "TASK",
                            sid,
                            task.get_task_name(),
                            "{:.2f}".format(task.get_price()),
                            str(task.is_completed()),
                        ])
                        f.write(task_line + "\n")
        except IOError as err:
            messagebox.showerror("File Save Error", "Could not save file: {}".format(err))

        self.sync_status_to_module2()

    def sync_status_to_module2(self):
        # Writes the Pending/Completed status back into bookings.txt so that
        # Module 2's "Manage & Search Bookings" table shows the same status.
        bookings_file = self.booking_manager.bookings_file
        try:
            with open(bookings_file, "r") as f:
                lines = f.read().splitlines()

            new_lines = []
            for line in lines:
                parts = line.strip().split("|")
                if len(parts) >= 5 and parts[0].strip() in self.bookings:
                    parts[3] = self.bookings[parts[0].strip()].get_status()
                    line = "|".join(parts)
                new_lines.append(line)

            with open(bookings_file, "w") as f:
                for line in new_lines:
                    f.write(line + "\n")
        except IOError:
            pass

    def build_ui(self):
        top_frame = LabelFrame(self.window, text="1. Selected Service Booking", padx=12, pady=10)
        top_frame.pack(fill=X, pady=(0, 10))

        lbl_booking = Label(
            top_frame, textvariable=self.booking_header_var, font=("Arial", 11, "bold")
        )
        lbl_booking.pack(side=LEFT)

        btn_choose = Button(
            top_frame,
            text="Change / Select Booking",
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            font=("Arial", 9, "bold"),
            padx=12,
            pady=5,
            command=self.open_select_booking_popup,
        )
        btn_choose.pack(side=RIGHT)

        progress_frame = LabelFrame(self.window, text="2. Maintenance Progress", padx=12, pady=10)
        progress_frame.pack(fill=X, pady=(0, 10))

        self.lbl_status = Label(
            progress_frame,
            textvariable=self.status_summary_var,
            font=("Arial", 10, "bold"),
        )
        self.lbl_status.pack(anchor=W)

        self.checklist_frame = LabelFrame(
            self.window,
            text="3. Maintenance Tasks (Click Button: Red = Pending | Green = Completed)",
            padx=15,
            pady=12,
        )
        self.checklist_frame.pack(fill=BOTH, expand=True, pady=(0, 12))

        action_frame = Frame(self.window)
        action_frame.pack(fill=X)
        action_frame.columnconfigure(0, weight=1)
        action_frame.columnconfigure(1, weight=1)

        btn_add = Button(
            action_frame,
            text="+ Add Extra Maintenance Task",
            bg="#0F172A",
            fg="white",
            activebackground="#334155",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            pady=10,
            command=self.open_add_task_popup,
        )
        btn_add.grid(row=0, column=0, sticky=EW, padx=(0, 6))

        btn_remove = Button(
            action_frame,
            text="- Remove Maintenance Task",
            bg="#991B1B",
            fg="white",
            activebackground="#7F1D1D",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            pady=10,
            command=self.open_remove_task_popup,
        )
        btn_remove.grid(row=0, column=1, sticky=EW, padx=(6, 0))

    def open_select_booking_popup(self):
        # Reload so bookings created in Module 2 after this window opened show up
        self.load_data()
        if self.selected_service_id not in self.bookings:
            booking_keys = list(self.bookings.keys())
            self.selected_service_id = booking_keys[0] if len(booking_keys) > 0 else None
        self.load_tasks_for_selected()

        popup = Toplevel(self.window)
        popup.title("Select Service Booking")
        popup.geometry("460x380")
        popup.configure(padx=15, pady=15)
        popup.transient(self.window)
        popup.grab_set()

        Label(
            popup,
            text="Click a Service Booking below to load its checklist:",
            font=("Arial", 10, "bold"),
        ).pack(anchor=W, pady=(0, 10))

        canvas = Canvas(popup, highlightthickness=0)
        scrollbar = Scrollbar(popup, orient=VERTICAL, command=canvas.yview)
        list_frame = Frame(canvas)

        list_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=list_frame, anchor=NW, width=410)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

        def choose_booking(sid):
            self.selected_service_id = sid
            self.load_tasks_for_selected()
            popup.destroy()

        for sid, booking in self.bookings.items():
            is_done = booking.get_status() == "Completed"
            bg_color = "#16A34A" if is_done else "#2563EB"
            active_bg = "#15803D" if is_done else "#1D4ED8"

            btn_text = "{}  |  {} ({})  —  [{}]".format(
                booking.get_service_id(),
                booking.get_reg_num(),
                booking.get_model(),
                booking.get_status(),
            )
            btn = Button(
                list_frame,
                text=btn_text,
                bg=bg_color,
                fg="white",
                activebackground=active_bg,
                activeforeground="white",
                font=("Arial", 10, "bold"),
                pady=8,
                padx=10,
                anchor=W,
                command=lambda s=sid: choose_booking(s),
            )
            btn.pack(fill=X, pady=4)

    def open_add_task_popup(self):
        if self.selected_service_id is None:
            messagebox.showwarning("No Booking", "Please select a Service Booking first.")
            return

        popup = Toplevel(self.window)
        popup.title("Add Extra Maintenance Task")
        popup.geometry("520x520")
        popup.configure(padx=15, pady=15)
        popup.transient(self.window)
        popup.grab_set()

        preset_frame = LabelFrame(
            popup, text="Option A: Click a Standard Maintenance Task to Add", padx=10, pady=10
        )
        preset_frame.pack(fill=BOTH, expand=True, pady=(0, 12))
        preset_frame.columnconfigure(0, weight=1)
        preset_frame.columnconfigure(1, weight=1)

        def add_and_close(name, price):
            booking = self.bookings[self.selected_service_id]
            booking.add_task(MaintenanceTask(name, price, False))
            self.save_data()
            self.load_tasks_for_selected()
            popup.destroy()

        for idx, (task_name, price) in enumerate(COMMON_MAINTENANCE_TASKS.items()):
            btn_label = "{}\n(RM {:.2f})".format(task_name, price)
            btn = Button(
                preset_frame,
                text=btn_label,
                bg="#E2E8F0",
                fg="#0F172A",
                activebackground="#CBD5E1",
                font=("Arial", 9, "bold"),
                pady=6,
                command=lambda n=task_name, p=price: add_and_close(n, p),
            )
            btn.grid(row=idx // 2, column=idx % 2, sticky=EW, padx=4, pady=4)

        custom_frame = LabelFrame(
            popup, text="Option B: Or Type a Custom Maintenance Task", padx=10, pady=10
        )
        custom_frame.pack(fill=X)

        name_var = StringVar()
        price_var = StringVar()

        Label(custom_frame, text="Task Name:").grid(row=0, column=0, sticky=W, pady=4)
        Entry(custom_frame, textvariable=name_var, width=32).grid(
            row=0, column=1, padx=8, pady=4, sticky=W
        )

        Label(custom_frame, text="Cost (RM):").grid(row=1, column=0, sticky=W, pady=4)
        Entry(custom_frame, textvariable=price_var, width=15).grid(
            row=1, column=1, padx=8, pady=4, sticky=W
        )

        def submit_custom():
            clean_name = name_var.get().strip()
            if clean_name == "":
                messagebox.showwarning("Missing Name", "Please enter a task name.", parent=popup)
                return

            # "|" is the separator in checklist_data.txt, so it can't be in a name
            if "|" in clean_name:
                messagebox.showwarning("Invalid Name", "Task name cannot contain the '|' character.", parent=popup)
                return

            try:
                cost = float(price_var.get().strip())
                if cost < 0:
                    raise ValueError("Cost cannot be negative")
            except ValueError:
                messagebox.showerror(
                    "Invalid Cost", "Please enter a valid positive number.", parent=popup
                )
                return

            add_and_close(clean_name, cost)

        Button(
            custom_frame,
            text="+ Add Custom Task",
            bg="#16A34A",
            fg="white",
            activebackground="#15803D",
            activeforeground="white",
            font=("Arial", 9, "bold"),
            padx=12,
            pady=6,
            command=submit_custom,
        ).grid(row=2, column=1, sticky=W, padx=8, pady=(6, 2))

    def open_remove_task_popup(self):
        if self.selected_service_id is None:
            messagebox.showwarning("No Booking", "Please select a Service Booking first.")
            return

        booking = self.bookings[self.selected_service_id]
        tasks = booking.get_tasks()

        if len(tasks) == 0:
            messagebox.showinfo("Empty Checklist", "There are no maintenance tasks to remove.")
            return

        popup = Toplevel(self.window)
        popup.title("Remove Maintenance Task")
        popup.geometry("460x380")
        popup.configure(padx=15, pady=15)
        popup.transient(self.window)
        popup.grab_set()

        Label(
            popup,
            text="Click a Maintenance Task below to REMOVE it:",
            font=("Arial", 10, "bold"),
            fg="#991B1B",
        ).pack(anchor=W, pady=(0, 10))

        canvas = Canvas(popup, highlightthickness=0)
        scrollbar = Scrollbar(popup, orient=VERTICAL, command=canvas.yview)
        list_frame = Frame(canvas)

        list_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=list_frame, anchor=NW, width=410)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

        def remove_and_close(idx):
            removed = booking.remove_task(idx)
            self.save_data()
            self.load_tasks_for_selected()
            popup.destroy()
            if removed is not None:
                messagebox.showinfo(
                    "Task Removed", "Removed: {}".format(removed.get_task_name())
                )

        for idx, task in enumerate(tasks):
            btn = Button(
                list_frame,
                text="Remove  ->  {}".format(str(task)),
                bg="#FEE2E2",
                fg="#7F1D1D",
                activebackground="#FECACA",
                activeforeground="#7F1D1D",
                font=("Arial", 10, "bold"),
                pady=8,
                padx=10,
                anchor=W,
                command=lambda i=idx: remove_and_close(i),
            )
            btn.pack(fill=X, pady=4)

    def load_tasks_for_selected(self):
        for widget in self.checklist_frame.winfo_children():
            widget.destroy()

        sid = self.selected_service_id
        if sid is None or sid not in self.bookings:
            self.booking_header_var.set("No booking selected")
            self.status_summary_var.set("")
            Label(
                self.checklist_frame,
                text="No service bookings found. Please create one in Module 2 (Service Booking) first.",
                fg="#64748B",
                font=("Arial", 10, "italic"),
            ).pack(pady=20)
            return

        booking = self.bookings[sid]
        self.booking_header_var.set(
            "{}  —  {} ({})".format(
                booking.get_service_id(), booking.get_reg_num(), booking.get_model()
            )
        )

        tasks = booking.get_tasks()
        if len(tasks) == 0:
            Label(
                self.checklist_frame,
                text="No maintenance tasks in this booking. Click '+ Add Extra Maintenance Task' below.",
                fg="#64748B",
                font=("Arial", 10, "italic"),
            ).pack(pady=20)
        else:
            for idx, task in enumerate(tasks):
                is_done = task.is_completed()
                bg_color = "#16A34A" if is_done else "#DC2626"
                active_color = "#15803D" if is_done else "#B91C1C"

                btn = Button(
                    self.checklist_frame,
                    text=str(task),
                    bg=bg_color,
                    fg="white",
                    activebackground=active_color,
                    activeforeground="white",
                    font=("Arial", 10, "bold"),
                    relief=RAISED,
                    bd=2,
                    padx=12,
                    pady=7,
                    anchor=W,
                    command=lambda i=idx: self.toggle_task_button(i),
                )
                btn.pack(fill=X, pady=4)

        self.refresh_progress_display()

    def toggle_task_button(self, task_index):
        booking = self.bookings[self.selected_service_id]
        tasks = booking.get_tasks()
        tasks[task_index].toggle_completed()
        booking.update_status()
        self.save_data()
        self.load_tasks_for_selected()

    def refresh_progress_display(self):
        booking = self.bookings[self.selected_service_id]
        total = len(booking.get_tasks())
        done = booking.get_completed_count()
        percent = (done / total * 100) if total > 0 else 0.0

        status_text = booking.get_status()
        status_color = "#16A34A" if status_text == "Completed" else "#DC2626"

        self.status_summary_var.set(
            "Overall Status: {}   ({} of {} tasks completed — {:.0f}%)".format(
                status_text, done, total, percent
            )
        )
        self.lbl_status.config(fg=status_color)


# Only one Module 3 window at a time (two windows would overwrite each other's saves)
checklist_app = None


def open_maintenance_checklist(parent_window):
    global checklist_app
    if checklist_app is not None and checklist_app.window.winfo_exists():
        checklist_app.window.lift()
        return
    checklist_app = MaintenanceChecklistApp(parent_window)


try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

create_reg_vehicle_file()

main_menu = tk.Tk()
main_menu.title("Vehicle Service Assistant System")
main_menu.geometry("1920x1080")

ttk.Style().configure("TButton", font=("Impact", 30, "bold"), foreground="black")

tk.Label(main_menu, text="Vehicle Service Assistant",
         font=("Gabriola", 50, "bold")).pack(anchor="nw", padx=10, pady=0)
ttk.Separator(main_menu, orient="horizontal").pack(fill="x", padx=20, pady=0)


def exit_app():
    if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
        main_menu.destroy()


def open_module(module_number):
    match module_number:
        case 1:
            open_vehicle_registration(main_menu)
        case 2:
            launch_app()
        case 3:
            open_maintenance_checklist(main_menu)
        case 4:
            messagebox.showinfo("Module 4", "Service Cost Calculator goes here.")
        case 5:
            messagebox.showinfo("Module 5", "Workshop Summary goes here.")
        case _:
            messagebox.showerror("Error", "Unknown module.")


menu_items = ((1, "Vehicle Registration"),
              (2, "Service Booking"),
              (3, "Vehicle Maintenance Checklist"),
              (4, "Service Cost Calculator"),
              (5, "Workshop Summary"))
for module_number, button_text in menu_items:
    ttk.Button(main_menu, text=button_text,
               command=lambda number=module_number: open_module(number)
               ).pack(fill="x", padx=70, pady=15)

ttk.Button(main_menu, text="Exit", command=exit_app).pack(fill="x", padx=70, pady=15)

main_menu.mainloop()