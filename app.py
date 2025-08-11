from nicegui import ui
from auth import Auth
from database import Database
from screens import Screens


db = Database()
sidebar_container = ui.column().classes("fixed left-0 top-0 h-screen w-16 bg-black justify-start items-center shadow-lg z-50")
content_area = ui.column().classes("ml-16 p-2").style("width: 96%;")
auth = Auth(content_area,sidebar_container)


auth.login_page()
ui.run(title="EduLocker", dark=False, reload=True)









