from pathlib import Path
import customtkinter as ctk
from PIL import Image, ImageTk
import cairosvg
from io import BytesIO

# TODO: Cache rendered icons to improve performance

def get_image(
        name: str, 
        width: int = 30, height: int = 30,
        half_opacity: bool = False,
        file_icon: bool = False,
        image_tk: bool = False
        ) -> ctk.CTkImage | ImageTk.PhotoImage:
    if any((x < 1 for x in (width, height))):
        raise ValueError("Width and height must be int values greater than zero.")

    if file_icon:
        #         this program / primelock f. / project f. / assets / file icons / image
        file_location = (Path(__file__).parent.parent / "assets" / "file_icons" / f"{name}.svg").absolute()
    else:
        #         this program / primelock f. / project f. / assets / image
        file_location = (Path(__file__).parent.parent / "assets" / f"{name}.svg").absolute()

    if not file_location.exists():
        raise FileNotFoundError("File does not exist:", file_location)
    if not file_location.is_file():
        raise ValueError("Path is not a file", file_location)

    
    png = cairosvg.svg2png(
        url=file_location,
        output_width=width,
        output_height=height,
    )
    if png is None:
        raise RuntimeError(f"Failed to render image: {file_location.name}")
    image = Image.open(BytesIO(png))
    if half_opacity:
        image = image.convert("RGBA")
        image.putalpha(image.getchannel("A").point(lambda x: x * 0.5))

    if image_tk:
        return ImageTk.PhotoImage(
            image,
            size=(width, height)
        )
    else:
        return ctk.CTkImage(
            image,
            size=(width, height)
            )
