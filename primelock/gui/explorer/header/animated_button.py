import customtkinter as ctk
from tkinter.font import Font
from typing import Literal
from math import ceil
from primelock.images import get_image
from primelock.constants import FONTS

class AnimatedButton(ctk.CTkButton):
    def __init__(
            self, 
            master,
            text: str,
            collapsed_width: int = 50,
            animation_time: int = 200,
            image_name: str | None = None,
            disabled: bool = False,
            compound: Literal["center", "top", "bottom", "left", "right"] = "left",
            corner_radius: int = 10,
            **kwargs
            ):
        super().__init__(
            master, 
            width=collapsed_width, 
            text="",
            anchor="w",
            compound=compound,
            corner_radius=corner_radius,
            **kwargs 
            )
        self.text = text
        self.image_name = image_name
        self.disabled = disabled
        self.set_disability(self.disabled)

        # AI helped me with this button length measuring
        text_width = Font.measure(
            self=ctk.CTkFont(FONTS.family), 
            text=self.text
            )
        icon_width = 30 if self.image_name else 0
        gap = 8 if icon_width and self.text else 0
        horizontal_padding = 40  # account for the button's left and right padding

        self.expanded_width = (
            icon_width + gap + text_width + horizontal_padding
        )

        self.collapsed_width = collapsed_width
        self.animation_time = animation_time
        self.steps = ceil(self.animation_time / 10)
        self.pixels_per_step = abs(self.expanded_width - self.collapsed_width) / self.steps
        self.after_expansion_id: str | None = None
        self.after_shrinkage_id: str | None = None

        if self.after_expansion_id is None:
            self.bind("<Enter>", lambda _: self.animate("expand"), add="+")
        if self.after_shrinkage_id is None:
            self.bind("<Leave>", lambda _: self.animate("shrink"), add="+")


    def animate(self, mode: Literal["expand", "shrink"]) -> None:
        width = self.cget("width")

        if mode == "expand" and self.is_hovered():
            if self.after_shrinkage_id is not None:
                self.after_cancel(self.after_shrinkage_id)
                self.after_shrinkage_id = None
            if width < self.expanded_width:
                self.animation_mode = "expansion"
                self.configure(width=min(width + self.pixels_per_step, self.expanded_width))
                self.after_expansion_id = self.after(self.steps, lambda: self.animate("expand"))
            else:
                self.configure(text=self.text)
        if mode == "shrink" and not self.is_hovered():
            if self.after_expansion_id is not None:
                self.after_cancel(self.after_expansion_id)
                self.after_expansion_id = None
            if width > self.collapsed_width:
                self.configure(text="")
                self.animation_mode = "shrinkage"
                self.configure(width=max(width - self.pixels_per_step * 2, self.collapsed_width))
                self.after_shrinkage_id = self.after(self.steps, lambda: self.animate("shrink"))


    # AI helped me with this
    def is_hovered(self) -> bool:
        x, y = self.winfo_pointerxy()

        x -= self.winfo_rootx()
        y -= self.winfo_rooty()

        return (
            0 <= x < self.winfo_width()
            and 0 <= y < self.winfo_height()
        )

    def set_disability(self, disabled: bool | None = None) -> bool:
        """Set disability of this button. If no argument is provided, disability will be switched. 
        This method returns the new state of disability."""
        if disabled is None:
            self.disabled = not self.disabled
        else:
            self.disabled = disabled

        if self.disabled:
            if self.image_name is not None:
                self.configure(image=get_image(self.image_name, half_opacity=True))
            self.configure(state="disabled")
            self.configure(cursor="arrow")  # normal cursor
        else:
            if self.image_name is not None:
                self.configure(image=get_image(self.image_name))
            self.configure(state="normal")
            self.configure(cursor="hand2")

        return self.disabled