from behave import given
import os
from PIL import Image


@given('a directory named "{dir_name}" containing:')
def step_impl(context, dir_name):
    os.makedirs(dir_name, exist_ok=True)
    if context.table:
        for row in context.table:
            filename = row["filename"]
            content_type = row.get("content_type", "valid_image")
            full_path = os.path.join(dir_name, filename)

            if content_type == "valid_image" or filename.endswith((".jpg", ".png")):
                img = Image.new("RGB", (100, 100), color="blue")
                img.save(full_path)
            else:
                with open(full_path, "w") as f:
                    f.write("This is not an image file.")
