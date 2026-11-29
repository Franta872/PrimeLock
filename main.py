import customtkinter as ctk
from primelock.gui.welcome.welcome import WelcomePage
from primelock.key_manager import VaultSession

class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PrimeLock")
        self.geometry("1200x800")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.key_manager: VaultSession

        self.welcome_page = WelcomePage(self, app=self)
        self.welcome_page.grid(row=0, column=0, sticky="nsew")


app = App()
app.mainloop()
