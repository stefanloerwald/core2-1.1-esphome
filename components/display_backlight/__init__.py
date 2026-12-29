import inspect
import esphome.codegen as cg
import esphome.config_validation as cv
from esphome import automation
from esphome.components import i2c
from esphome.const import CONF_BRIGHTNESS, CONF_ID

DEPENDENCIES = ["i2c"]
_SYNC_KW = (
    {"synchronous": True}
    if "synchronous" in inspect.signature(automation.register_action).parameters
    else {}
)

display_backlight_ns = cg.esphome_ns.namespace("display_backlight")
DisplayBacklightComponent = display_backlight_ns.class_(
    "DisplayBacklightComponent", cg.Component, i2c.I2CDevice
)
DisplayBacklightComponentPtr = DisplayBacklightComponent.operator("ptr")

TurnOffAction = display_backlight_ns.class_("TurnOffAction", automation.Action)
TurnOnAction = display_backlight_ns.class_("TurnOnAction", automation.Action)
ToggleAction = display_backlight_ns.class_("ToggleAction", automation.Action)
SetBrightnessAction = display_backlight_ns.class_("SetBrightnessAction", automation.Action)

TOGGLE_ACTION_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.use_id(DisplayBacklightComponent),
    }
)

@automation.register_action(
    "display_backlight.toggle", ToggleAction, TOGGLE_ACTION_SCHEMA, **_SYNC_KW
)
async def display_backlight_toggle_to_code(config, action_id, template_arg, args):
    paren = await cg.get_variable(config[CONF_ID])
    return cg.new_Pvariable(action_id, template_arg, paren)
@automation.register_action(
    "display_backlight.turn_on", TurnOnAction, TOGGLE_ACTION_SCHEMA, **_SYNC_KW
)
async def display_backlight_turn_on_to_code(config, action_id, template_arg, args):
    paren = await cg.get_variable(config[CONF_ID])
    return cg.new_Pvariable(action_id, template_arg, paren)
@automation.register_action(
    "display_backlight.turn_off", TurnOffAction, TOGGLE_ACTION_SCHEMA, **_SYNC_KW
)
async def display_backlight_turn_off_to_code(config, action_id, template_arg, args):
    paren = await cg.get_variable(config[CONF_ID])
    return cg.new_Pvariable(action_id, template_arg, paren)


@automation.register_action(
    "display_backlight.set_brightness",
    SetBrightnessAction,
    cv.Schema(
        {
            cv.Required(CONF_ID): cv.use_id(DisplayBacklightComponent),
            cv.Required(CONF_BRIGHTNESS): cv.templatable(cv.percentage),
        }
    ),
    **_SYNC_KW,
)
async def display_backlight_set_brightness_to_code(config, action_id, template_arg, args):
    paren = await cg.get_variable(config[CONF_ID])
    var = cg.new_Pvariable(action_id, template_arg, paren)
    template_ = await cg.templatable(config[CONF_BRIGHTNESS], args, float)
    cg.add(var.set_brightness(template_))
    return var

CONFIG_SCHEMA = (
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(DisplayBacklightComponent),
            cv.Optional(CONF_BRIGHTNESS, default=1.0): cv.percentage,
        }
    )
    .extend(i2c.i2c_device_schema(0x34))
)

async def to_code(config):
    cg.add_global(display_backlight_ns.using)
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await i2c.register_i2c_device(var, config)

    if CONF_BRIGHTNESS in config:
        conf = config[CONF_BRIGHTNESS]
        cg.add(var.set_brightness(conf))
