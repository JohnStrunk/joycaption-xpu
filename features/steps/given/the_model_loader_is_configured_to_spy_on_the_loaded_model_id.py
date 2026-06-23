from behave import given


@given("the model loader is configured to spy on the loaded model ID")
def step_impl(context):
    context.should_spy_model_id = True
