"""Drag and drop into Maya to add the ColorChanger tool to the current shelf.
"""

import json
import os
import sys

from maya import cmds
from maya import mel

root_dir=os.path.dirname(__file__)
sys.path.append(root_dir)


def onMayaDroppedPythonFile(obj):
    """Install ColorChanger on the current shelf."""

    # Get name of current shelf
    shelves_parent_layout=mel.eval('$temp=$gShelfTopLevel')
    current_shelf_name=cmds.tabLayout(
        shelves_parent_layout,
        query=True,
        selectTab=True,
    )

    # Load button data
    button_data_path=f'{root_dir}/data/color_changer_button.json'
    with open(button_data_path, 'r') as f:
        imported_data=json.load(f)

    # Create button
    for button_data_dict in imported_data:
        # Build absolute icon path
        relative_icon_path=button_data_dict['icon']
        absolute_icon_path=relative_icon_path.format(root_dir=root_dir)

        # Format command string with current root_dir
        unformatted_command_string=button_data_dict['command_string']
        command_string=unformatted_command_string.format(root_dir=root_dir)
        
        # Create button
        cmds.shelfButton(
            label=button_data_dict['toolname'],
            parent=current_shelf_name,
            sourceType=button_data_dict['source_type'],
            annotation=button_data_dict['tooltip'],
            image=absolute_icon_path,
            imageOverlayLabel=button_data_dict['icon_label'],
            command=command_string,
        )

    print("#### ColorChanger successfully installed.")
    return
#