"""Drag and drop into Maya to add the CurveColorChanger tool to the current
shelf.
"""

import json
import os
import sys

from maya import cmds
from maya import mel

root_dir=os.path.dirname(__file__)
sys.path.append(root_dir)


def onMayaDroppedPythonFile(obj):
    """Installs ColorChanger on the current shelf."""

    # Get name of current shelf
    shelves_parent_layout=mel.eval('$temp=$gShelfTopLevel')
    current_shelf_name=cmds.tabLayout(
        shelves_parent_layout,
        query=True,
        selectTab=True,
    )

    # Load button data
    button_data_path='{root_dir}/data/color_changer_button.json'.format(root_dir=root_dir)
    with open(button_data_path, 'r') as f:
        imported_data=json.load(f)

    # Create button
    for button_data_dict in imported_data:
        # Build absolute icon path
        relative_icon_path=button_data_dict['icon']
        icon=relative_icon_path.format(root_dir=root_dir)
        
        # Create button
        cmds.shelfButton(
            label=button_data_dict['toolname'],
            parent=current_shelf_name,
            sourceType=button_data_dict['source_type'],
            annotation=button_data_dict['tooltip'],
            image=icon,
            imageOverlayLabel=button_data_dict['icon_label'],
            command=button_data_dict['command_string'],
        )

    print("#### ColorChanger successfully installed.")
    return
#