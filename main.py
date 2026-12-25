import customtkinter as ctk
from primelock.gui.welcome.welcome import WelcomePage
from primelock.key_manager import VaultSession
from primelock.database.session import DBSession
from primelock.gui.explorer.explorer import ExplorerPage

class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PrimeLock")
        self.geometry("1200x800")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.key_manager: VaultSession
        self.db_manager: DBSession

        self.welcome_page = WelcomePage(self, app=self)
        self.welcome_page.grid(row=0, column=0, sticky="nsew")

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_close(self) -> None:
        try:
            try:
                self.db_manager.db.close()  # if db manager is initialized
            except AttributeError:
                return  # if not, destroy this window
            if self.db_manager.tmp_folder is not None:  # if tmp folder is initialized
                self.db_manager.tmp_folder.cleanup()  # if yes, delete it
        finally:
            self.destroy()

    def open_explorer(self) -> None:
        self.welcome_page.grid_remove()
        self.explorer_page = ExplorerPage(self, self.db_manager)
        self.explorer_page.grid(row=0, column=0, sticky="nsew")


app = App()
app.mainloop()
