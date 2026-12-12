"""le peft factice du harnais v16 — la plomberie seule."""


def set_peft_model_state_dict(model, sd):
    return sd


def get_peft_model_state_dict(model):
    return {"factice": True}
