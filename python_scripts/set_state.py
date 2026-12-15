# /config/python_scripts/set_state.py
#
# Forcefully updates the state and/or attributes of any Home Assistant entity
# without losing its existing attributes.
# Note: Make sure `python_script:` is enabled in your configuration.yaml.

entity_id = data.get("entity_id")
new_state = data.get("state")

if entity_id:
    # 1. Read the current entity object from Home Assistant if it already exists
    current_object = hass.states.get(entity_id)
    
    if current_object:
        # If the entity exists, preserve its current attributes and fallback state
        state_value = new_state if new_state is not None else current_object.state
        # Use .copy() instead of dict() for safe attribute copying in HA sandbox
        attributes = current_object.attributes.copy()
    else:
        # If the entity does not exist yet (creating it for the first time)
        state_value = new_state if new_state is not None else "unknown"
        attributes = {}

    # 2. Append or overwrite any additional attributes passed via service data
    for key, value in data.items():
        if key not in ["entity_id", "state"]:
            attributes[key] = value

    # 3. Write the updated state and attributes back to Home Assistant
    hass.states.set(entity_id, state_value, attributes)
