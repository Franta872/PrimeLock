import customtkinter as ctk
from cryptography.fernet import InvalidToken
from tkinter import messagebox
from primelock.constants import COLORS, FONTS, SIZES
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from primelock.database.session import DBSession
from primelock.constants import SelectedItem

class TextEditWindow(ctk.CTkToplevel):
    def __init__(
            self, 
            master,
            file_item: SelectedItem,
            db_manager: "DBSession"
            ) -> None:
        super().__init__(master, fg_color=COLORS.background)
        self.resizable(width=True, height=True)
        self.geometry("1100x700")
        self.transient(master.winfo_toplevel())  # keep it associated with the main window
        self.title("Edit text file")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.file_item = file_item

        if file_item.get("type") == "directory":
            raise IsADirectoryError

        self.db_manager: "DBSession" = db_manager
        encrypted_data = self.db_manager.get_file_data(file_item.get("id"))
        if encrypted_data == b"":
            data = b""
        else:
            try:
                data = self.master.winfo_toplevel().key_manager.decrypt(encrypted_data)  # type: ignore
            except InvalidToken:
                self.destroy()
                messagebox.showerror(
                    title="Error!",
                    message="Error occurred when decrypting this file."
                )
                return

        try:
            file_text = data.decode(encoding="utf-8")
        except UnicodeDecodeError:
            messagebox.showerror(
                title="Decoding error!",
                message="This file can't be decoded!"
            )
            self.destroy()
            return

        self.file_name_label = ctk.CTkLabel(
            self, 
            text=file_item.get("name"),
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.heading
            ),
            text_color=COLORS.text
            )
        self.file_name_label.grid(row=0, column=0, pady=10, padx=20, sticky="ew")

        self.file_contents_entry = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(
                size=SIZES.section,
                family=FONTS.family
            ),
            fg_color=COLORS.surface,
            border_color=COLORS.border,
            border_width=3,
            corner_radius=14,
            text_color=COLORS.text
        )
        self.file_contents_entry.grid(row=1, column=0, pady=(5, 10), padx=20, sticky="nsew")
        self.file_contents_entry.insert("1.0", file_text)

        self.open_button = ctk.CTkButton(
            self,
            text="Save",
            font=ctk.CTkFont(
                size=SIZES.section,
                family=FONTS.family
            ),
            corner_radius=15,
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.text,
            cursor="hand2",
            command=self.save_data
            )
        self.open_button.grid(row=2, column=0, padx=20, pady=(10, 20), sticky="ew")

        self.after(50, self.bring_to_front)

    def bring_to_front(self) -> None:
        self.lift()
        self.grab_set()  # block interaction with other app windows
        self.file_contents_entry.focus_set()

    def save_data(self) -> None:
        try:
            plaintext = self.file_contents_entry.get("1.0", "end-1c").encode(encoding="utf-8")
            #                            first character - end of the text, excluding that automatic newline
        except UnicodeEncodeError:
            messagebox.showerror(
                title="Encoding error!",
                message="This file can't be encoded!"
            )
            return
        
        size = len(plaintext)
        ciphertext = self.master.winfo_toplevel().key_manager.encrypt(plaintext)  # type: ignore

        self.db_manager.save_file_data(self.file_item.get("id"), ciphertext, size)
        self.master.open_folder()  # type: ignore
        self.destroy()
