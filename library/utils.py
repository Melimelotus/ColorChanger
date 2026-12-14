"""Collection of functions useful for coding, merged with another collection
that held basic functions to use in Maya. Stripped bare for portfolio purposes.
"""


from maya import cmds


def list_shapes_under_transform(transform_name):
    """Return a list of all shapes under a given transform node."""
    shapes=cmds.listRelatives(transform_name, shapes=True)
    if not shapes:
        return []
    return shapes


def normalise_color_value(value):
    """Normalise the color value: from an integer between 0 and 255,
    return a float between 0 and 1."""
    return float(value)/255.0

#