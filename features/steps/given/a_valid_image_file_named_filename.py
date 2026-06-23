from behave import given
from PIL import Image


@given('a valid image file named "{filename}"')
def step_impl(context, filename):
    img = Image.new("RGB", (100, 100), color="red")
    img.save(filename)
