from nicegui import ui
from screens import Screens
from database import Database

class Auth:
    def __init__(self, content_area,sidebar_container):
        self.db = Database()
        self.sidebar_container = sidebar_container
        self.content_area = content_area

    def sign_up_page(self):
        self.content_area.clear()
        with self.content_area:
            self.signin_container = ui.column().classes("w-full h-full")
            self.sign_up_page_display()


    def sign_up_page_display(self):
        self.signin_container.clear()

        with self.signin_container:
            with ui.row().classes("flex w-full h-screen"):  # ✅ Ensure full width & height
                # Left Section - Image
                ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\Sign in page.png").style("width: 40%; height: 100vh; object-fit: cover;")

                # Right Section - Sign Up Form
                with ui.column().classes("flex items-center justify-center").style("width:50%; height: 100vh;"):  # ✅ Proper alignment
                    with ui.row().classes("w-full items-center gap-4"):
                        ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\file.png").classes("ml-36").style("width: 40px; height: 40px;")
                        ui.label("EduLocker").classes("text-5xl font-bold")

                    ui.label("Enter your full Name").classes("text-xl font-bold self-start ml-36 mt-4")
                    name = ui.input("Full Name").classes("w-2/3 p-2 border rounded-md self-start ml-36")

                    #checking validations. putting constraints on name.
                    name_error = ui.label("").classes("text-red-500 text-sm self-start ml-36")  # Error message placeholder

                    def validate_name():
                        if not name.value.replace(" ", "").isalpha():
                            name_error.set_text("Name can only contain alphabets (no numbers or special characters).")
                        else:
                            name_error.set_text("")

                    name.on("blur", validate_name)  # Run validation when input loses focus


                    ui.label("Enter Password").classes("text-xl font-bold self-start ml-36")
                    password = ui.input("Password", password=True).classes("w-2/3 p-2 border rounded-md self-start ml-36")

                    #checking validations. putting constraints on password.
                    password_error = ui.label("").classes("text-red-500 text-sm self-start ml-36")  # Error message placeholder

                    def validate_password():
                        if len(password.value) < 8:
                            password_error.set_text("Password must be at least 8 characters long.")
                        else:
                            password_error.set_text("")

                    password.on("blur", validate_password)  # Validate password when input loses focus

                    with ui.row().classes("w-full items-center gap-4 self-start ml-36"):
                        ui.label("Select your role").classes("text-xl font-bold")
                        role_selector = ui.select(["admin", "student"], value="student").classes("w-1/3 p-2 border rounded-md")


                    ui.button("REGISTER", on_click=lambda: attempt_registration()).classes(
                        "bg-blue-500 hover:bg-blue-600 text-white p-3 rounded-md w-2/3 mt-2 transition duration-300 self-start ml-36"
                    )


                    # Login Link
                    with ui.row().classes("items-center mt-4"):
                        ui.label("Already have an account?")
                        ui.button("LOG IN", on_click=self.login_page).classes("bg-blue-500 text-white p-2 rounded-md")

                    #checking the validations after clicking register
                    def attempt_registration():
                        validate_name()
                        validate_password()

                        if name_error.text == "" and password_error.text == "":
                            self.handle_sign_up(name.value, password.value, role_selector.value)

    def handle_sign_up(self, name, password, role):
        if name and password:
            self.db.register_user(name, password, role)
            ui.notify("Sign Up Successful! Please log in.", type="positive")
            self.login_page()  # Redirect to login
        else:
            ui.notify("All fields are required!", type="negative")


    def login_page(self):
        self.content_area.clear()
        with self.content_area:
            self.login_container = ui.column().classes("w-full h-full")
            self.login_page_display()

    def login_page_display(self):
        self.login_container.clear()

        with self.login_container:
            with ui.row().classes("flex w-full h-screen"):
                # Left Section - Image
                ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\Sign in page.png").style("width: 40%; height: 100vh; object-fit: cover;")

                # Right Section - Login Form
                with ui.column().classes("flex items-center justify-center").style("width:56%; height: 100vh;"):  # ✅ Proper alignment
                    with ui.row().classes("w-full justify-center items-center gap-4"):
                        ui.image(r"C:\Users\Harshad koli\PycharmProjects\EduLocker\icons\file.png").style("width: 40px; height: 40px;")
                        ui.label("EduLocker").classes("text-5xl font-bold")

                    ui.label("Enter your name").classes("text-2xl font-bold self-start ml-36 mt-6")
                    name = ui.input("Name").classes("w-3/5 p-2 border rounded-md self-start ml-36")

                    ui.label("Enter your Password").classes("text-2xl font-bold self-start ml-36")
                    password = ui.input("Enter your Password", password=True).classes("w-3/5 p-2 border rounded-md self-start ml-36")

                    ui.button("LOG IN", on_click=lambda: self.handle_login(name.value, password.value)).classes(
                        " self-start ml-36 bg-blue-500 hover:bg-blue-600 text-white p-3 rounded-md w-3/5 mt-4 transition duration-300"
                    )

                    # Sign-Up Link
                    with ui.row().classes("items-center mt-4"):
                        ui.label("Don't have an account?")
                        ui.button("SIGN UP", on_click=self.sign_up_page).classes(
                            "bg-blue-500 text-white p-2 rounded-md")

    def handle_login(self, name, password):
        role = self.db.verify_login(name, password)
        if role:
            ui.notify(f"Welcome, {name}!", type="positive")
            self.load_home_screen(name, role)
        else:
            ui.notify("Invalid credentials!", type="negative")

    def load_home_screen(self, name, role):
        self.content_area.clear()
        screens = Screens(name, role,self.content_area,self.sidebar_container)
        print("now calling setup ui")
        screens.setup_ui()

