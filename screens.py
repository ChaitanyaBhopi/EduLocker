import os
import tempfile
from nicegui import ui
from database import Database
import webbrowser


class Screens:
    def __init__(self,name, user_role,content_area,sidebar_container):
        self.sidebar_container = None
        self.user_role = user_role
        self.student_cards = []
        self.sidebar_container = sidebar_container
        self.content_area = content_area
        self.db = Database()
        self.current_user = name
        self.sidebar_expanded = False
        self.user_id = self.db.get_user_id(self.current_user)
        #self.setup_ui()

    def setup_ui(self):
        self.content_area.clear()
        with self.sidebar_container:
            ui.button("☰", on_click=self.toggle_sidebar).classes("text-white bg-transparent text-2xl")
        self.home_screen()

    #Expands and collapses the sidebar dynamically.
    def toggle_sidebar(self):
        self.sidebar_container.clear()
        with self.sidebar_container:
            self.sidebar_expanded = not self.sidebar_expanded  # Toggle state

        if self.sidebar_expanded:
            with self.sidebar_container:
                with ui.column().classes("fixed left-0 top-0 h-screen w-64 bg-gray-900 text-white p-4 shadow-lg z-50"):
                    with ui.row().classes("w-full justify-between items-center mb-6"):
                        ui.label("🗃️ EduLocker").classes("text-2xl font-bold")
                        ui.button("✖",color="#c40233", on_click=self.toggle_sidebar).classes("w-1/8 bg-red-500 text-white rounded")

                    #Sidebar Navigation Buttons
                    button_actions = [
                        ("Home", r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\home.png",self.home_screen),
                        ("Shared Vaults", r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\bookmark-white.png",lambda: self.vault_screen('shared')),
                        ("Personal Vaults", r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\bookmark-white.png",lambda: self.vault_screen('personal')),
                    ]

                    count = 0
                    for name, icon, func in button_actions:
                        if count == 1:  # Insert separator after the 1st button
                            ui.separator().classes("bg-gray-500 h-0.5 w-full my-2")

                        with ui.row().classes("w-full p-2 hover:border-l-4 border-blue-500 cursor-pointer").on("click",lambda e,f=func: f()):
                            ui.image(icon).classes("w-5 h-5")  # Ensures image loads correctly
                            ui.label(name).classes("text-left ml-2").style("cursor: pointer;")

                        count += 1

                    ui.button("Logout", on_click=self.logout).classes("bg-red-500 text-white p-2 rounded")

        else:
            # Collapsed Sidebar (Small Strip)
            with self.sidebar_container:
                with ui.column().classes(
                        "fixed left-0 top-0 h-screen w-16 bg-black justify-start items-center shadow-lg"):
                    ui.button("☰", on_click=self.toggle_sidebar).classes("text-white bg-transparent text-2xl")

    #homescreen code
    def home_screen(self):
        #the main screen. The screen which opens when opening the app

        self.content_area.clear()
        with self.content_area:
            #display name of app with image
            with ui.row().classes("w-full justify-between p-1"):
                with ui.row():
                    ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\file.png").style("width: 34px; height: 34px; margin-top: 4px")
                    ui.label("EduLocker").classes("text-4xl font-bold")
                with ui.row().classes("text-center mr-16"):
                    ui.icon("notifications").classes("text-2xl cursor-pointer")
                    ui.icon("account_circle").classes("text-2xl cursor-pointer")

            ui.separator()

            #displays welcome with search bar,notification and acc circle
            with ui.row().classes("w-full justify-between"):
                ui.label(f"Welcome to EduLocker {self.current_user}").classes("text-xl font-bold text-blue-600")
                #with ui.row():
                 #   ui.input(placeholder="🔎 Search...").style("position:absolute; top:91px; right:115px; width: 220px; height: 20px;")

            ui.separator()

            #displays two clickable cards (shared vault and personal vault)
            with ui.row().classes("justify-center gap-10 mt-6"):
                    with ui.card().on("click", lambda: self.vault_screen("shared")).classes("flex flex-col items-center justify-center").style("width: 300px; height: 160px; cursor: pointer;"):
                        #passed the parameter shared to the function vault_screen, telling it to open the vault screen of shared vault when clicked
                        ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\folder (1).png").style("width: 35px; height: 35px;")
                        ui.label("Shared Vaults").classes("text-lg text-center")

                    with ui.card().on("click", lambda: self.vault_screen("personal")).classes("flex flex-col items-center justify-center").style("width: 300px; height: 160px; cursor:pointer;"):
                        #passed the parameter personal to the function vault_screen, telling it to open the vault screen of personal vault when clicked
                        ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\box.png").style("width: 35px; height: 35px;")
                        ui.label("Personal Vaults").classes("text-lg text-center")

    #vault screen-handles both shared and personal vault screen. shows all vaults available in it
    def vault_screen(self, vault_type):
        #shows the available vaults in shared and personal vault

        self.content_area.clear()
        with self.content_area:
            #checking what type of vault is clicked in home screen and pass it to vault_title
            #so vault title is variable that stores whether the vault is shared or personal
             vault_title = "Shared Vaults" if vault_type == "shared" else "Personal Vaults"
            #for app name, notification and account circle
             with ui.row().classes("w-full justify-between item-center"):
                 with ui.row():
                      ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\file.png").style("width: 34px; height: 34px; margin-top: 4px")
                      ui.label(vault_title).classes("text-4xl font-bold")
                 with ui.row().classes("items-center mr-16"):
                      ui.button("Go Back", on_click=lambda: self.home_screen()).classes("bg-blue-600 text-white p-2 rounded")
                      ui.icon("notifications").classes("text-2xl cursor-pointer")
                      ui.icon("account_circle").classes("text-2xl cursor-pointer")

             ui.separator()

             #vault title with search bar
             with ui.row().classes("w-full justify-between items-center"):
                 with ui.row().classes("items-center gap-5"):
                     if self.user_role == "admin" or vault_type == "personal":  # Only show Create Vault button for admins
                         ui.button("+ Create New Vault", color="#646ce4", on_click=lambda: self.create_vault(vault_type)).classes("bg-blue-600 text-white p-2 rounded")
                     if vault_type == "shared" and self.user_role == "student":
                         ui.button("🔑 Join Vault", on_click=self.join_vault_popup).classes("bg-green-600 text-white p-2 rounded")

                 #with ui.row():
                  #   ui.input(placeholder="🔎 Search...").style("position:absolute; top:95px; right:90px; width: 220px; height: 20px;")

             ui.separator()

             #shows all available vaults in the respective vault clicked by user
             vaults = self.db.get_vaults(self.user_id, vault_type)
             with ui.row().classes("gap-6 p-4"):
                 for vault in vaults:
                      with ui.card().on("click", lambda v=vault: self.prompt_password(vault_type, v)).classes("flex flex-col items-center justify-center").style("width: 260px; height: 160px; cursor: pointer;"):
                        # category_screen is called once the card(vault) is clicked. passing the parameters vault_type and v (v is the particular vault in shared vault/personal vault).
                        ui.icon("radio_button_unchecked").classes("text-4xl")
                        ui.label(vault).classes("text-lg")

    #category screen-handles both shared and personal vaults. shows all category available in it
    def category_screen(self, vault_type, vault_name):
        self.content_area.clear()

        with self.content_area:
            with ui.row().classes("w-full justify-between items-center"):
                ui.label(f"{vault_name} Vault").classes("text-3xl font-bold")
                with ui.row().classes("items-center mr-16"):
                    ui.button("Go Back", on_click=lambda: self.vault_screen(vault_type)).classes("bg-blue-600 text-white p-2 rounded")
                    ui.icon("notifications").classes("text-2xl cursor-pointer")
                    ui.icon("account_circle").classes("text-2xl cursor-pointer")

            ui.separator()

            with ui.row().classes("w-full justify-between gap-4 items-center"):
                if self.user_role == "student":
                    with ui.row():
                        ui.label(f"Categories in {vault_name} vault").classes("text-blue-600 text-bold text-xl p-2 rounded")

                        def leave_vault_popup():
                            with ui.dialog() as leave_vault_dialog, ui.card().classes("p-4").style("width: 400px;"):
                                ui.label(f"Do you want to leave the {vault_name} vault?").classes("text-xl font-bold")
                                with ui.row().classes("w-full justify-between items-center mt-4"):
                                    ui.button("Cancel", color="#c40233",on_click=lambda: leave_vault_dialog.close()).classes("bg-blue-500 text-white p-2 rounded")
                                    db = Database()
                                    vault_id = db.get_vault_id(vault_name, self.user_id, vault_type)
                                    ui.button("Leave", color="#c40233", on_click=lambda: (db.remove_student_from_vault(self.user_id, vault_id), leave_vault_dialog.close(),self.vault_screen(vault_type),
                                    ui.notify("Left the vault successfully", type="positive"))).classes("bg-blue-500 text-white p-2 rounded")
                            leave_vault_dialog.open()

                    ui.button("Leave", color="#c40233", on_click=lambda: leave_vault_popup()).classes("bg-blue-500 text-white p-2 rounded")

                elif vault_type == "personal" or self.user_role == "admin":  # Show Create Category button for admins in shared and everyone in personal
                    with ui.row():
                        if self.user_role == "admin":
                            ui.button("+ Create Category", color="#646ce4", on_click=lambda: self.create_category(vault_type, vault_name)).classes("bg-blue-600 text-white p-2 rounded")
                            ui.button("Audit Log", color="#646ce4", on_click=lambda: self.audit_log_screen(vault_name, vault_type)).classes("bg-blue-600 text-white p-2 rounded")
                            ui.button("Student list",color="#646ce4", on_click=lambda: self.student_list_screen(vault_name, vault_type)).classes("bg-blue-500 text-white p-2 rounded")
                        elif vault_type == "personal":
                            ui.button("+ Create Category", color="#646ce4",on_click=lambda: self.create_category(vault_type, vault_name)).classes("bg-blue-600 text-white p-2 rounded")
                            ui.button("Audit Log", color="#646ce4",on_click=lambda: self.audit_log_screen(vault_name, vault_type)).classes("bg-blue-600 text-white p-2 rounded")

                    with ui.row():
                        #ui.input(placeholder="🔎 Search...").style("position:absolute; top:91px; right:128px; width: 220px; height: 20px;")
                        if self.user_role == "admin":
                            ui.button("Share vault", on_click=lambda: self.show_vault_code(vault_name)).classes("bg-blue-500 text-white p-2 rounded")

                            def vault_delete_popup():
                                with ui.dialog() as delete_dialog, ui.card().classes("p-4").style("width: 400px;"):
                                    ui.label(f"Do you want to delete the {vault_name} vault?").classes("text-xl font-bold")
                                    ui.label("Deleting Vault will delete all categories along with all the student submissions in it").classes("text-sm font-medium text-red-600")
                                    with ui.row().classes("w-full justify-between items-center mt-4"):
                                        ui.button("Cancel",color="#c40233", on_click=lambda: delete_dialog.close()).classes("bg-blue-500 text-white p-2 rounded")
                                        db = Database()
                                        vault_id = db.get_vault_id(vault_name,self.user_id,vault_type)
                                        ui.button("Delete", color="#c40233", on_click=lambda:( db.delete_vault(vault_id), delete_dialog.close(), self.vault_screen(vault_type), ui.notify("Vault deleted successfully", type="positive"))).classes("bg-blue-500 text-white p-2 rounded")
                                delete_dialog.open()
                            ui.button("Delete",color="#c40233", on_click=vault_delete_popup).classes("bg-blue-500 text-white p-2 rounded")

                        elif vault_type == "personal":
                            ui.label(f"Categories in {vault_name} vault").classes("text-blue-600 text-bold text-xl p-2 rounded")

                            def vault_delete_popup():
                                with ui.dialog() as delete_dialog, ui.card().classes("p-4").style("width: 400px;"):
                                    ui.label(f"Do you want to delete the {vault_name} vault?").classes("text-xl font-bold")
                                    ui.label("Deleting Vault will delete all categories along with all the documents in it").classes("text-sm font-medium text-red-600")
                                    with ui.row().classes("w-full justify-between items-center mt-4"):
                                        ui.button("Cancel",color="#c40233", on_click=lambda: delete_dialog.close()).classes("bg-blue-500 text-white p-2 rounded")
                                        db = Database()
                                        vault_id = db.get_vault_id(vault_name,self.user_id,vault_type)
                                        ui.button("Delete", color="#c40233", on_click=lambda:( db.delete_vault(vault_id), delete_dialog.close(), self.vault_screen(vault_type), ui.notify("Vault deleted successfully", type="positive"))).classes("bg-blue-500 text-white p-2 rounded")
                                delete_dialog.open()
                            ui.button("Delete",color="#c40233", on_click=vault_delete_popup).classes("bg-blue-500 text-white p-2 rounded")

            ui.separator()

            with ui.row().classes("gap-4 p-4"):
                for category in self.get_from_db(self.user_id,vault_type,"category",vault_name):
                    with ui.card().on("click", lambda c=category: self.file_details_screen(vault_type,c, vault_name)).classes("flex flex-col items-center justify-center").style("width: 260px; height: 160px; cursor: pointer;"):
                         ui.icon("radio_button_unchecked").classes("text-4xl")
                         ui.label(category).classes("text-lg")

    #once a category is clicked, shows the details with student submission records
    def file_details_screen(self, vault_type, category_name, vault_name):
        """Displays the File Details Screen using Cards"""
        self.content_area.clear()

        # Fetch category details from DB
        category_details = self.get_category_details_from_db(category_name)
        created_date = category_details["created_date"]
        due_date = category_details["due_date"]
        description = category_details["description"]
        uploaded = category_details["uploaded"]
        total = category_details["total_students"]

        with self.content_area:
            # Header with category name
            with ui.row().classes("w-full justify-between items-center"):
                ui.label(f"Category: {category_name}").classes("text-3xl font-bold")
                with ui.row().classes("items-center"):
                    ui.button("Go Back", on_click=lambda: self.category_screen(vault_type,vault_name)).classes("bg-blue-600 text-white p-2 rounded")
                    ui.icon("notifications").classes("text-2xl cursor-pointer")
                    ui.icon("account_circle").classes("text-2xl cursor-pointer")

            ui.separator()

            # Dates row
            with ui.column().classes("w-full gap-1"):
                with ui.row().classes("w-full justify-between"):
                    with ui.row().classes("justify-start gap-10 mt-2"):
                        ui.label(f"Created Date: {created_date}").classes("text-md text-gray-600")
                        ui.label(f"Due Date: {due_date}").classes("text-md text-gray-600")

                    with ui.row():
                        def category_delete_popup():
                            with ui.dialog() as delete_dialog, ui.card().classes("p-4").style("width: 400px;"):
                                ui.label(f"Do you want to delete the category: {category_name}?").classes("text-xl font-bold")
                                ui.label("Deleting category will also delete all the student submissions in it").classes("text-sm font-medium text-red-600")
                                with ui.row().classes("w-full justify-between items-center mt-4"):
                                    ui.button("Cancel", color="#c40233", on_click=lambda: delete_dialog.close()).classes("bg-blue-500 text-white p-2 rounded")
                                    db = Database()
                                    category_id = self.get_category_id(category_name)
                                    ui.button("Delete", color="#c40233", on_click=lambda: (db.delete_category(category_id), delete_dialog.close(),self.category_screen(vault_type, vault_name))).classes("bg-blue-500 text-white p-2 rounded")
                            delete_dialog.open()

                        if self.user_role == "admin":
                            ui.button("Delete", color="#c40233", on_click=category_delete_popup).classes("bg-blue-500 text-white p-2 rounded self")

                with ui.row():
                    # Description box
                    ui.label(f"Description: {description}").classes("text-md text-gray-700 mt-2")

            # Buttons for Admin & Personal Vault
            with ui.row().classes("gap-4 mt-7"):
                #if vault_type == "personal" or self.user_role == "admin":
                 #   ui.button("Edit Description", color="#646ce4").classes("text-white p-2 rounded")
                  #  ui.button("Notify/Add Remark",color="#646ce4").classes("text-white p-2 rounded")
                ui.button("Upload Files",color="#646ce4",on_click=lambda: self.upload_file_popup(category_name)).classes("text-white p-2 rounded")
                if self.user_role == "admin":
                    ui.button("Report Generation",color="#646ce4", on_click=lambda: self.reportgeneration_popup(category_name)).classes("text-white p-2 rounded")
                elif self.user_role == "student":
                    ui.button("Google Forms",color="#646ce4", on_click=lambda: self.reportgeneration_popup(category_name)).classes("text-white p-2 rounded")

            # Small separator
            ui.separator().classes("w-1/2 mt-1").style("height: 4px; background-color: #646ce4;")

            # File submission count
            ui.label(f"Uploaded: {uploaded}/{total}").classes("text-md text-gray-700 mt-2")

            with ui.row().classes("w-full justify-between items-center"):
                ui.label("Name").classes("text-md")
                ui.label("Submitted Date").classes("text-md")
                ui.label("Status").classes("text-md")
                self.search = ui.input(placeholder="🔎 Search Student...", on_change=self.filter_cards).classes("w-1/5 p-1 border rounded")

            # Cards Section for Student Submissions
            self.card_container = ui.column().classes("w-full")  # Use column for vertical stacking

            # Load Student Submission Cards
            self.load_student_cards(category_name)

    #in file details screen-loads the student submission details in table like form in file details screen
    def load_student_cards(self, category_name):
        self.card_container.clear()
        self.student_cards = []
        students = self.get_student_submissions(self.user_id,category_name)  # Fetch students from DB

        for student in students:
            with self.card_container:
                # Create card and store reference for filtering
                card = ui.card().classes(
                    "w-full p-3 shadow-sm flex flex-row items-center justify-between rounded-none")  # Full width and horizontal layout
                self.student_cards.append((card, student["name"].lower()))  # Store reference for filtering

                with card:
                    # Student Name
                    ui.label(f"{student['name']}").classes("text-lg font-bold w-1/4")
                    ui.label(f"{student['date']}").classes("text-gray-600 w-1/4")
                    ui.label(f"{student['status']}").classes("text-gray-700 w-1/4")

                    # Open File Button (For All Users)
                    ui.button("📂 Open File", on_click=lambda file_id=student['file_id']: self.open_file(file_id)).classes(
                            "bg-blue-500 text-white p-2 rounded"
                    )

                        # Actions Button (Only for Admins)
                    if self.user_role == "admin":
                        ui.button("⚙ Actions", on_click=lambda s=student: self.show_action_popup(s,category_name)).classes(
                                "bg-gray-500 text-white p-2 rounded ml-2"
                        )
                    if self.user_role == "student":
                        ui.button("Delete",color="#c40233", on_click=lambda s=student: self.delete_student_submission(s, category_name)).classes("text-white p-2 rounded ml-2")

    #in file details screen-filters the student submission details when searched for particular student in file details screen
    def filter_cards(self):
        search_value = self.search.value.lower()  # Get text input from the search field
        for card, student_name in self.student_cards:
            if search_value in student_name:
                card.set_visibility(True)  # Show the card if the search value matches
            else:
                card.set_visibility(False)  # Hide the card if the search value does not match

   #in file details screen-pop up when "action" button is clicked in table of student submission records
    def show_action_popup(self, student, category_name):
        with ui.dialog() as dialog, ui.card().classes("p-4 w-96").style("width: 560px; height: 614px;"):
            with ui.row().classes("w-full justify-between items-center"):
                ui.label(f"Manage {student['name']}'s Submission").classes("text-xl font-bold")
                ui.button("✖", color="#c40233", on_click=dialog.close).classes("w-1/6 bg-red-500 text-white p-2 rounded w-full mt-2")

            ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

            ui.label(f"Status: {student['status']}").classes("text-md mt-2")
            ui.label(f"Submitted date: {student['date']}")
            ui.button("Open File", on_click=lambda file_id=student['file_id']: self.open_file(file_id)).classes()

            ui.separator()

            with ui.column().classes("w-full justify-start"):
                with ui.column():
                    ui.label("Approve Submission?").classes("text-md text-gray-700 mt-2")
                    ui.button("✔ Approve", on_click=lambda: self.approve_submission(student,category_name, dialog)).classes("bg-green-500 text-white p-2 rounded mt-1")
                    ui.button("⚠ Notify to Resubmit", on_click=lambda: self.notify_resubmit(student,category_name, dialog)).classes("bg-yellow-500 text-white p-2 rounded ")

                with ui.column():
                    ui.label("Add Remark on file").classes("text-md text-gray-700 mt-2")
                    ui.button("📝 Add Remark", on_click=lambda: self.send_remark(student, dialog)).classes("bg-gray-500 text-white p-2 rounded w-full")

                with ui.column():
                    ui.label("Delete Submission").classes("text-md text-gray-700 mt-2")
                    ui.button("Delete",color="#c40233", on_click=lambda: self.delete_submission(student,category_name, dialog)).classes("text-white p-2 rounded w-full")

        dialog.open()
    #approve, notify resubmit and open button in "action" pop up. send remark is part of "future integrations" for now
    def approve_submission(self, student,category_name, dialog):
        """Marks submission as 'submitted'."""
        db = Database()
        db.update_submission_status(student['file_id'], "approved")
        ui.notify(f"Approved submission of {student['name']}")
        self.load_student_cards(category_name)  # Refresh the screen
        dialog.close()
    def notify_resubmit(self, student,category_name, dialog):
        """Marks submission as 'pending' and notifies the student."""
        db = Database()
        db.update_submission_status(student['file_id'], "pending")
        #ui.notify(f"Sent resubmission request to {student['name']}")
        ui.notify("Notification under development...")
        self.load_student_cards(category_name)  # Refresh the screen
        dialog.close()
    def send_remark(self, student, dialog):
        ui.notify("feature under development")
        dialog.close()
    def open_file(self, file_id):
        # Get file data from DB (BLOB format)
        query = "SELECT filename, file_data FROM files WHERE id = %s"
        result = self.db.execute_query(query, (file_id,), fetch=True)

        if not result:
            ui.notify("File not found!", type="warning")
            return

        elif result:
             filename, file_bytes = result[0]  # Extract filename and file data

             # Use system's temp directory
             temp_dir = tempfile.gettempdir()
             temp_path = os.path.join(temp_dir, filename)

             # Save file temporarily
             with open(temp_path, "wb") as f:
                 f.write(file_bytes)

             # Open file with default application
             webbrowser.open(temp_path)
        else:
            ui.notify("Can't open this file format", type="warning")
    def delete_submission(self, student,category_name, dialog):
        db = Database()
        db.delete_submission(student['file_id'])
        ui.notify(f"Deleted submission of {student['name']}")
        self.load_student_cards(category_name)  # Refresh the screen
        dialog.close()
    def delete_student_submission(self, student,category_name):
        db = Database()
        db.delete_submission(student['file_id'])
        ui.notify(f"Deleted submission of {student['name']}")
        self.load_student_cards(category_name)

    #takes info of available vaults and category from database.py and returns it
    def get_from_db(self, user_id, vault_type, data_type,vault_name):
        """Fetches vaults or categories from the database with proper visibility rules."""
        db = Database()

        if data_type == "vault":
            if vault_type == "shared":
                # Admins see their created vaults, students see only joined vaults
                query = """
                SELECT name FROM vaults 
                WHERE type = 'shared' 
                AND (owner_id = %s OR id IN (SELECT vault_id FROM vault_members WHERE user_id = %s))
                """
                return [row[0] for row in db.execute_query(query, (user_id, user_id), fetch=True)]

            elif vault_type == "personal":
                # Personal vaults: Only the creator can see them
                query = "SELECT name FROM vaults WHERE type = 'personal' AND owner_id = %s"
                return [row[0] for row in db.execute_query(query, (user_id,), fetch=True)]

        elif data_type == "category":
                # Fetch categories inside the given vault
            query = """
            SELECT name FROM categories 
            WHERE vault_id IN (
            SELECT id FROM vaults 
            WHERE name = %s 
            AND (owner_id = %s OR id IN (SELECT vault_id FROM vault_members WHERE user_id = %s))
            )
            """
            return [row[0] for row in self.db.execute_query(query, (vault_name, user_id, user_id), fetch=True)]

        return []

    #takes details of particular category(date,description,etc) from database.py and returns it
    def get_category_details_from_db(self, category_name):
        """Fetch category details from DB instead of hardcoded values."""
        query = """
        SELECT c.created_date, c.due_date, c.description, 
        (SELECT COUNT(DISTINCT f.uploader_id) FROM files f WHERE f.category_id = c.id) AS uploaded, 
        (SELECT COUNT(vm.user_id) FROM vault_members vm WHERE vm.vault_id = c.vault_id) AS total_students
        FROM categories c WHERE c.name = %s
    
        """
        result = self.db.execute_query(query, (category_name,), fetch=True)
        if result:
            created_date, due_date, description, uploaded, total_students = result[0]
            return {
                "created_date": created_date,
                "due_date": due_date,
                "description": description,
                "uploaded": uploaded or 0,
                "total_students": total_students or 0
            }
        return {}

    #takes the data to be shown in the student submission record table and returns it
    def get_student_submissions(self, user_id, category_name):

        if self.user_role == "student":
            query = """
                SELECT f.id, u.name, f.upload_date, f.status 
                FROM files f
                JOIN users u ON f.uploader_id = u.id
                WHERE f.category_id = (SELECT id FROM categories WHERE name = %s) 
                AND f.uploader_id = %s
            """
            results = self.db.execute_query(query, (category_name, user_id), fetch=True)

        elif self.user_role == "admin":
            query = """
                SELECT f.id, u.name, f.upload_date, f.status 
                FROM files f
                JOIN users u ON f.uploader_id = u.id
                WHERE f.category_id = (SELECT id FROM categories WHERE name = %s)
            """
            results = self.db.execute_query(query, (category_name,), fetch=True)

        return [
            {
                "file_id": row[0],  # File ID (needed for opening files)
                "name": row[1],  # Student's Name
                "date": row[2].strftime('%Y-%m-%d') if row[2] else "--",  # Format Date (if available)
                "status": row[3],  # File Status
            }
            for row in results
        ]

    #pop up for create vault button
    def create_vault(self, p_vault):
        with ui.dialog() as dialog, ui.card().classes("p-4 w-96").style("width: 560px;"):
            ui.label("Create New Vault").classes("text-2xl font-bold")

            ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

            ui.label("Enter vault name and select vault type:").classes("text-md")
            vault_name = ui.input("vault name").classes("w-full p-2 border rounded")
            if self.user_role == "admin" and p_vault == "personal":
                vault_type = ui.select(["personal"], value="personal").classes("w-full p-2 border rounded")
            elif self.user_role == "admin":
                vault_type = ui.select(["shared"], value="shared").classes("w-full p-2 border rounded")
            elif p_vault == "personal":
                vault_type = ui.select(["personal"], value="personal").classes("w-full p-2 border rounded")

            ui.label("Set the vault password").classes("text-md")
            vault_password = ui.input("Password").classes("w-full p-2 border rounded")

            # checking validations. putting constraints on password.
            password_error = ui.label("").classes("text-red-500 text-sm self-start ml-36")  # Error message placeholder
            def validate_password():
                if len(vault_password.value) < 8:
                    password_error.set_text("Password must be at least 8 characters long.")
                else:
                    password_error.set_text("")

            vault_password.on("blur", validate_password)


            with ui.row().classes("w-full justify-between items-center mt-6"):
                ui.button("Cancel",color="#c40233", on_click=dialog.close).classes("bg-gray-400 text-white p-2 rounded")
                ui.button("Create", on_click=lambda: self.submit_vault(vault_name.value, vault_type.value,vault_password.value, dialog)).classes(
                "bg-blue-600 text-white p-2 rounded")

        dialog.open()

    #submit button in create vault pop up
    def submit_vault(self, vault_name, vault_type,vault_password, dialog):
        """Saves the vault to the database"""
        if vault_name:
            self.db.create_vault(vault_name, self.user_id, vault_type,vault_password)
            ui.notify(f"Vault '{vault_name}' created!")
            self.vault_screen(vault_type)
        else:
            ui.notify("Vault name is required!", type="negative")
        dialog.close()

    #pop up for create category  button
    def create_category(self,vault_type, vault_name):
        with ui.dialog() as dialog, ui.card().classes("p-4").style("width: 700px;"):
            ui.label(f"Create Category in {vault_name}").classes("text-2xl font-bold")

            ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

            ui.label("Enter category details:").classes("text-md")
            category_name = ui.input("Category Name").classes("w-full p-2 border rounded")
            description = ui.input("Description").classes("w-full p-2 border rounded")
            created_date = ui.input("Created Date (YYYY-MM-DD)").classes("w-full p-2 border rounded")
            due_date = ui.input("Due Date (YYYY-MM-DD)").classes("w-full p-2 border rounded")

            with ui.row().classes("w-full justify-between items-center mt-6"):
                ui.button("Cancel",color="#c40233", on_click=dialog.close).classes("text-white p-2 rounded")
                ui.button("Create",on_click=lambda: self.submit_category(vault_type, vault_name, category_name.value, description.value,
                                                            due_date.value,created_date.value, dialog)).classes("bg-blue-600 text-white p-2 rounded")

        dialog.open()

    #submit button in create category pop up
    def submit_category(self, vault_type, vault_name, category_name, description, due_date,created_date, dialog):
        """Saves the category to the database"""
        if category_name:
            db = Database()
            db.create_category(vault_name, category_name, description, due_date,created_date)
            ui.notify(f"Category '{category_name}' created successfully!")
            self.category_screen(vault_type, vault_name)  # Refresh category list
        else:
            ui.notify("Category name cannot be empty!", type="warning")
        dialog.close()

    #pop of upload file
    def upload_file_popup(self, category_name):
        uploaded_files = []  # Store uploaded file

        with ui.dialog() as dialog, ui.card().classes("p-4 w-96"):
            ui.label("Upload File").classes("text-xl font-bold")

            ui.separator().classes("w-1/2").style("height: 2px; background-color: #646ce4;")

            ui.upload(
                label="Choose a file",
                multiple=False,
                on_upload=lambda e: uploaded_files.append(e)  # Store uploaded file
            )

            # Upload Button (calls process_file_upload with stored file)
            ui.label("click on the cloud icon after selecting the file").classes("italic")

            with ui.row().classes("w-full justify-between items-center mt-6"):
                ui.button("Cancel",color="#c40233", on_click=dialog.close).classes("bg-red-400 text-white p-2 rounded")

                ui.button("Done", on_click=lambda: self.process_file_upload(category_name, uploaded_files, dialog)) \
                .classes("bg-blue-500 text-white p-2 rounded")

        dialog.open()

    #storing the uploaded file in DB
    def process_file_upload(self, category_name, uploaded_files, dialog):
        if not uploaded_files:
            ui.notify("No file selected!", type="negative")
            return

        uploaded_file = uploaded_files[0]  # Get first uploaded file
        file_data = uploaded_file.content.read()  # Read file content
        filename = uploaded_file.name  # Get filename

        db = Database()
        success = db.upload_file(category_name, self.user_id, filename, file_data)  # Pass user_id instead of name

        if success:
            ui.notify(f"File '{filename}' uploaded successfully!", type="positive")
            self.load_student_cards(category_name)  # Update screen dynamically
        else:
            ui.notify("Failed to upload file. Please try again.", type="negative")

        dialog.close()

   #popup for joining a vault. enter vault code
    def join_vault_popup(self):
        with ui.dialog() as dialog, ui.card().classes("p-4 w-96"):
            ui.label("Join a vault").classes("text-2xl font-bold")

            ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

            with ui.row().classes("w-full justify-between items-center mt-2"):
                ui.label("Enter Vault Code:").classes("text-xl font-bold")
                vault_code = ui.input("Vault Code")

            with ui.row().classes("w-full justify-between items-center mt-6"):
                ui.button("Cancel",color="#c40233", on_click=dialog.close).classes("bg-gray-400 text-white")
                ui.button("Join", on_click=lambda: self.join_vault(vault_code.value, dialog))


        dialog.open()

    #calls the database and passes the vault code
    def join_vault(self, vault_code, dialog):
        success = self.db.join_vault(self.user_id, vault_code)
        if success:
            ui.notify("Vault joined successfully!", type="positive")
            self.vault_screen("shared")
        else:
            ui.notify("Invalid vault code!", type="negative")
        dialog.close()

    #popup for showing vault code
    def show_vault_code(self, vault_name):
        vault_code = self.db.get_vault_code(vault_name)
        if not vault_code:
            ui.notify("Vault code not found!", type="negative")
            return

        with ui.dialog() as dialog, ui.card().classes("p-4 w-96"):
            ui.label(f"Vault Code for {vault_name} vault").classes("text-xl font-bold")
            ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

            ui.label("Copy the code and share it with students")

            def copy_to_clipboard(text: str):
                safe_text = text.replace('"', '\\"')
                ui.run_javascript(f'''
                        navigator.clipboard.writeText("{safe_text}");
                        window.$nicegui.notify("Vault code copied!");
                    ''')

            ui.label(f"{vault_code}").classes("text-xl font-bold text-blue-500")
            with ui.row().classes("w-full justify-between items-center"):
                ui.button("Close",color="#c40233", on_click=dialog.close).classes("bg-gray-400 text-white")
                ui.button("Copy", on_click=lambda: (copy_to_clipboard(vault_code),ui.notify('Vault code copied!')))


        dialog.open()

    #Audit log screen- setting up everything
    def audit_log_screen(self, vault_name, vault_type):
        self.content_area.clear()


        with self.content_area:
            with ui.row().classes("w-full justify-between items-center"):
                ui.label("📜 Audit Log").classes("text-2xl font-bold")
                ui.button("Go Back", on_click=lambda: self.category_screen(vault_type, vault_name)).classes("bg-blue-500 text-white p-2 rounded")

            ui.separator()

            ui.label("Search the submission record of a student in any category").classes("text-md font-bold text-blue-600")

            ui.separator()

            categories = self.get_categories(vault_name)
            students = self.get_students_in_vault(vault_name)

            # Category Multi-Select
            with ui.row().classes("w-full justify-start items-center"):
                ui.label("Select category").classes("font-bold text-xl")
                category_select = ui.select(["All"] + categories, value="All", multiple=True).classes("w-1/3 border rounded")

            # Student Name Dropdown (Must Select One)
            with ui.row().classes("w-full justify-start items-center"):
                ui.label("Select Name").classes("font-bold text-xl")
                student_select = ui.select(["Select a Student"] + students, value="Select a Student").classes("w-1/3 border rounded")

            # Search Button
            ui.button("🔍 Search", on_click=lambda: self.display_audit_log(vault_name, category_select.value,student_select.value)).classes("bg-blue-600 text-white p-2 rounded")
            # Submission Records Container
            self.audit_log_container = ui.column().classes("w-full mt-4")

    #display students in audit log
    def display_audit_log(self, vault_name, selected_categories, selected_student):
        self.audit_log_container.clear()


        # Prevent search if inputs are not given
        if selected_student == "Select a Student":
            ui.notify("Please select a student!", type="warning")
            return

        category_ids = None if "All" in selected_categories else [self.get_category_id(cat) for cat in
                                                                  selected_categories]
        student_id = self.get_student_id(selected_student)

        # Fetch records
        db = Database()
        vault_id = self.get_vault_id(vault_name)
        audit_records = db.get_audit_log(vault_id, category_ids, student_id)

        # Display Results
        if not audit_records:
            ui.label("No submissions found for the selected student.").classes("text-gray-500")
            return

        with self.audit_log_container:
            ui.label(f"📌 {selected_student}'s Submissions").classes("text-lg font-bold mb-2")

            for record in audit_records:
                with ui.card().classes("w-full p-3 shadow-sm flex flex-row items-center justify-between"):
                    ui.label(f"{record['category']}").classes("text-lg font-bold w-1/4")
                    ui.label(f"{record['date']}").classes("text-gray-600 w-1/4")
                    ui.label(f"{record['status']}").classes("text-gray-700 w-1/4")

                # Open File Button
                    if record["file_id"]:
                        ui.button("📂 Open", on_click=lambda file_id=record["file_id"]: self.open_file(file_id)).classes(
                                "bg-blue-500 text-white p-2 rounded")

                # Actions Button
                    if self.user_role == "admin":
                        ui.button("⚙ Actions", on_click=lambda r=record: self.show_action_popup(r)).classes(
                            "bg-gray-500 text-white p-2 rounded ml-2")

    #student list screen in a vault- setting up everything
    def student_list_screen(self, vault_name, vault_type):
        with ui.dialog() as dialog, ui.card().classes("p-4").style("width: 500px; height: 600px; overflow-y: auto;"):
            with ui.row().classes("w-full justify-between items-center"):
                ui.label(f"Students in {vault_name} vault").classes("text-2xl font-bold p-2")
                ui.button("✖", color="#c40233", on_click=dialog.close).classes("w-1/6 bg-red-500 text-white rounded w-full mt-2")

            ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

            with ui.row().classes("w-full justify-between items-center"):
                ui.label("Students list").classes("text-lg font-bold")
                self.search_name = ui.input(placeholder="🔎 Search for a Student",on_change=self.filter_student_list).classes("p-1 border rounded")

            self.student_container = ui.column().classes("w-full gap-4")

            self.display_student_list(vault_name, vault_type)

        dialog.open()

    #displaying the students names
    def display_student_list(self, vault_name, vault_type):
        self.student_container.clear()
        self.student_list = []
        students = self.get_students_in_vault(vault_name)

        for student in students:
            with self.student_container:
                card = ui.card().classes("w-full p-3 shadow-sm flex flex-row items-center justify-start rounded-none")
                self.student_list.append((card, student.lower()))  # Store reference for filtering

                with card:
                    with ui.row().classes("w-full justify-between items-center"):
                        ui.label(f"{student}").classes("text-lg font-bold")

                        def student_remove_popup():
                            with ui.dialog() as delete_student_dialog, ui.card().classes("p-4").style("width: 400px;"):
                                ui.label(f"Do you want to remove {student} from {vault_name} vault?").classes("text-xl font-bold")
                                ui.label("Removing student will also remove all their submissions").classes("text-sm font-medium text-red-600")
                                with ui.row().classes("w-full justify-between items-center mt-4"):
                                    ui.button("Cancel", color="#c40233", on_click=delete_student_dialog.close()).classes("bg-blue-500 text-white p-2 rounded")
                                    db = Database()
                                    vault_id = self.get_vault_id(vault_name)
                                    student_id = self.get_studentid(student, vault_id)
                                    ui.button("Remove", color="#c40233", on_click=lambda: (db.remove_student_from_vault(student_id, vault_id), delete_student_dialog.close(),self.category_screen(vault_type, vault_name),
                                                                                           ui.notify("Removed student from vault successfully", type="positive"))).classes("bg-blue-500 text-white p-2 rounded")
                            delete_student_dialog.open()

                        ui.button("Remove", color="#c40233",on_click=lambda:student_remove_popup()).classes("bg-blue-600 text-white p-2 rounded")

    #search bar in student list screen
    def filter_student_list(self):
        search_value = self.search_name.value.lower()  # Convert search input to lowercase
        for card, student_name in self.student_list:
            if search_value in student_name:
                card.set_visibility(True)  # Show card if name matches
            else:
                card.set_visibility(False)  # Hide card if no match

    #getting all categories in a vault from the DB
    def get_categories(self, vault_name):
        query = "SELECT name FROM categories WHERE vault_id = (SELECT id FROM vaults WHERE name = %s)"
        return [row[0] for row in self.db.execute_query(query, (vault_name,), fetch=True)]
    #getting all the students in a vault- for displaying students name in student list, and for audit log
    def get_students_in_vault(self, vault_name):
        query = "SELECT u.name FROM users u JOIN vault_members vm ON u.id = vm.user_id WHERE vm.vault_id = (SELECT id FROM vaults WHERE name = %s)"
        return [row[0] for row in self.db.execute_query(query, (vault_name,), fetch=True)]

    def get_category_id(self, category_name):
        """Fetch category ID from name."""
        query = "SELECT id FROM categories WHERE name = %s"
        result = self.db.execute_query(query, (category_name,), fetch=True)
        return result[0][0] if result else None
    def get_vault_id(self, vault_name):
        query = "SELECT id FROM vaults WHERE name = %s"
        result = self.db.execute_query(query, (vault_name,), fetch=True)
        return result[0][0] if result else None
    def get_student_id(self, student_name):
        """Fetch student ID from name."""
        query = "SELECT id FROM users WHERE name = %s"
        result = self.db.execute_query(query, (student_name,), fetch=True)
        return result[0][0] if result else None
    def get_studentid(self, student_name, vault_id):
        """Fetch user_id from users + vault_members where name and vault_id match"""
        db = Database()
        db.cursor.execute("""
            SELECT u.id FROM users u
            JOIN vault_members vm ON u.id = vm.user_id
            WHERE u.name = %s AND vm.vault_id = %s
        """, (student_name, vault_id))

        result = db.cursor.fetchone()
        return result[0] if result else None

    #password popup while opening a vault- only for admins & personal vaults
    def prompt_password(self,vault_type, vault_name):
        if vault_type == "personal" or self.user_role == "admin":
            with ui.dialog() as dialog, ui.card().classes("p-4 w-96"):
                vault_id= self.db.get_vault_id(vault_name,self.user_id,vault_type)
                ui.label("Enter Vault Password").classes("text-lg font-bold")

                password_input = ui.input(password=True).classes("w-full p-2 border rounded")

                with ui.row().classes("justify-between items-center mt-4"):
                    ui.button("Cancel", on_click=dialog.close).classes("bg-gray-400 text-white p-2 rounded")
                    ui.button("Submit",on_click=lambda: self.validate_vault_access(vault_id, password_input.value, vault_type,vault_name,dialog)).classes(
                        "bg-blue-600 text-white p-2 rounded")
            dialog.open()

        else:
            self.category_screen(vault_type, vault_name)

    #Validate the password and open the vault if correct
    def validate_vault_access(self, vault_id, entered_password, vault_type,vault_name, dialog):
        if self.db.check_password(vault_id, entered_password):
            dialog.close()
            self.category_screen(vault_type, vault_name)  # Open vault
        else:
            ui.notify("Incorrect password!", type="negative")

    #report generation popup- setting up everything
    def reportgeneration_popup(self, category_name):
        db = Database()
        #db.cursor.execute("SELECT id FROM categories WHERE name = %s", (category_name,))
        #category_id = db.cursor.fetchone()
        category_id = self.get_category_id(category_name)

        with ui.dialog() as dialog, ui.card().classes("p-4").style("width: 700px; height: 900px;"):
            if self.user_role == "admin":
                ui.label("Report Generation").classes("text-xl font-bold")
                ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

                ui.label("Instructions:").classes("font-bold")
                ui.label("► Click Generate form to create a Google form").classes("text-sm")
                ui.label("► Click on Add forms to add the google form to the list").classes("text-sm")

                with ui.row().classes("w-full justify-start mt-6"):
                    ui.button("Generate form").props('href=https://forms.google.com target=_blank')

                    def add_form_dialog():
                        with ui.dialog() as add_dialog, ui.card().classes("p-4").style("width: 400px;"):
                            ui.label("Add Google Form").classes("text-lg font-bold")
                            ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")
                            ui.label("Enter a Title and paste the responder link of the form").classes("text-sm")
                            title = ui.input("Form Title").classes("w-full")
                            url = ui.input("Responder link").classes("w-full")

                            def save_form():
                                if title.value and url.value:
                                    db.add_form_to_db(title.value, url.value, category_id, self.user_id)
                                    add_dialog.close()
                                    dialog.close()
                                    ui.notify("Form added successfully", type= "positive")

                            ui.button("Save", on_click=save_form).classes("mt-2")
                        add_dialog.open()

                    ui.button("Add Form", on_click=add_form_dialog)

            elif self.user_role == "student":
                ui.label("Google Forms").classes("text-xl font-bold")
                ui.separator().classes("w-2/3").style("height: 2px; background-color: #646ce4;")

                ui.label("Fill the necessary Google Forms").classes("text-sm")

            ui.separator().style("height: 1px; background-color: #646ce4;")

            ui.label(f"List of forms in {category_name}:").classes("text-md font-bold")
            self.form_container = ui.column().classes("w-full gap-4")
            self.display_formlist(category_id)
        dialog.open()

    #displaying all the added forms
    def display_formlist(self,category_id):
        self.form_container.clear()
        self.form_list = []
        db = Database()
        forms = db.form_in_category(category_id)

        for form_title, form_url in forms:
            with self.form_container:
                with ui.card().classes("w-full p-3 shadow-sm flex flex-row items-center justify-between rounded"):
                    ui.label(form_title).classes("text-md font-medium")
                    ui.link("Open", form_url).props("target=_blank")
                    #ui.button("Open").props(f'href={form_url} target=_blank')

    #pop for logout
    def logout_popup(self):
        with ui.dialog() as dialog, ui.card().classes("p-4 w-96"):
            ui.label("Confirm Logout?").classes("text-xl font-bold")
            with ui.row().classes("w-full justify-between items-center mt-6"):
                ui.button("cancel",color="#c40233", on_click=dialog.close).classes("bg-red-400 text-white p-2 rounded")
                ui.button("confirm",on_click=self.logout).classes("bg-blue-500 text-white p-2 rounded")

    #calling auth for logging out
    def logout(self):
        from auth import Auth
        self.sidebar_container.clear()
        auth = Auth(self.content_area, self.sidebar_container)
        auth.login_page()




