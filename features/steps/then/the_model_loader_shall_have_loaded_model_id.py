from behave import then


@then('the model loader shall have loaded "{model_id}"')
def step_impl(context, model_id):
    assert context.spy_loaded_model_id == model_id, (
        f"Expected model loader to have loaded '{model_id}', but got '{context.spy_loaded_model_id}'."
    )
