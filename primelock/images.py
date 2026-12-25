from pathlib import Path
import customtkinter as ctk
from PIL import Image
import cairosvg
from io import BytesIO

def get_image(name: str, width: int = 30, height: int = 30, half_opacity: bool = False) -> ctk.CTkImage:
    if any((x < 1 for x in (width, height))):
        raise ValueError("Width and height must be int values greater than zero.")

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
    if (image := Image.open(BytesIO(png))) is None:
        raise RuntimeError(f"Failed to render image: {file_location.name}")
    if half_opacity:
        image = image.convert("RGBA")
        image.putalpha(image.getchannel("A").point(lambda x: x * 0.5))

    return ctk.CTkImage(
        image,
        size=(width, height)
        )
