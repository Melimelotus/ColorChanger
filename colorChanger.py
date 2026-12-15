"""Module that holds the classes required to build the ColorChanger tool.

Shared for portfolio purposes.
"""

from functools import partial

from maya import cmds
import maya.utils as mutils

from library import utils


class ColorOverrides():
    """Holds data and methods for changing the color overrides of objects."""

    def __init__(self):
        self.maya_color_indices_dict={
            0: [120,120,120],
            1: [0,0,0],
            2: [64,64,64],
            3: [153,153,153],
            4: [155,0,40],
            5: [0,4,96],
            6: [0,0,255],
            7: [0,70,25],
            8: [38,0,67],
            9: [200,0,200],
            10: [138,72,51],
            11: [63,35,31],
            12: [153,38,0],
            13: [255,0,0],
            14: [0,255,0],
            15: [0,65,153],
            16: [255,255,255],
            17: [255,255,0],
            18: [100,220,255],
            19: [67,255,163],
            20: [255,176,176],
            21: [228,172,121],
            22: [255,255,199],
            23: [0,153,84],
            24: [161,106,48],
            25: [158,161,48],
            26: [104,161,48],
            27: [48,161,93],
            28: [48,161,161],
            29: [48,103,161],
            30: [111,48,161],
            31: [161,48,106],
        }
        return
    
    def reset_color_override_attribute(self, node, *_):
        """Disable and reset all color override attributes."""
        cmds.setAttr(f'{node}.overrideEnabled', False)
        cmds.setAttr(f'{node}.overrideColor', 0)
        cmds.setAttr(f'{node}.overrideRGBColors', False)
        cmds.setAttr(f'{node}.overrideColorRGB', 0, 0, 0)
        return
    
    def set_custom_override_color(self, targets_list, rgb_values, *_):
        """Set a custom override color for the selection.
            Args:
                - targets_list: list of str.
                    Objects whose overrideColor attributes must be changed.
                - rgb_values: list of three float.
                    Floats min value: 0
                    Floats max value: 1
        """
        for target in targets_list:
            # Activate override
            cmds.setAttr(f'{target}.overrideEnabled', True)
            cmds.setAttr(f'{target}.overrideRGBColors', True)

            # Override with custom color
            cmds.setAttr(f'{target}.overrideColorRGB', *rgb_values)
        return
    
    def set_indexed_override_color(self, targets_list, color_index, *_):
        """Set an indexed override color for the selection.
            Args:
                - targets_list: list of str.
                    Objects whose overrideColor attributes must be changed.
                - color_index: int.
                    Index of the color to apply.
        """
        for target in targets_list:
            # Activate override
            cmds.setAttr(f'{target}.overrideEnabled', True)
            cmds.setAttr(f'{target}.overrideRGBColors', False)

            # Override with index
            cmds.setAttr(f'{target}.overrideColor', color_index)
        return
    #


class ColorChangerUI(ColorOverrides):
    """Interface. Change the override color on the selected objects."""

    def __init__(self):
        ColorOverrides.__init__(self)
        self.window_name="colorChanger"

        # Controllers are created and assigned later
        self.apply_to_shapes_controller=str()
        self.custom_color_canvas=str()
        self.color_index_controllers_list=list()
        self.hue_slider_controllers_list=list()
        self.reset_overrides_controller=str()

        # Create window
        if cmds.window(self.window_name, query=True, exists=True):
            cmds.deleteUI(self.window_name)
        cmds.window(self.window_name, title="Color Changer")
        cmds.window(self.window_name, edit=True, width=300, height=253)
        return
    
    def populate(self):
        """Create the contents of the window."""
        main_layout=cmds.columnLayout(
            adjustableColumn=True,
            rowSpacing=5,
            columnOffset=['both', 2],
            columnAlign='left',
        )
        cmds.separator(style='none', h=5)

        cmds.columnLayout(
            adjustableColumn=True,
            columnOffset=['left', 8],
            columnAlign='left',
        )
        
        # Description
        cmds.text(
            label="Change the color override attribute of selected objects."
        )
        cmds.separator(style='none', h=5)

        # Create controller: apply_to_shapes
        self.apply_to_shapes_controller=cmds.checkBox(
            label="Apply to Shapes",
            value=True,
        )

        cmds.setParent(main_layout)
        cmds.separator(style='in', h=2)

        # Tabs: color index & custom color
        tabs=cmds.tabLayout()

        color_index_tab=cmds.columnLayout(
            adjustableColumn=True,
            columnOffset=['both', 10],
            columnAlign='center',
            parent=tabs,
        )
        custom_color_tab=cmds.columnLayout(
            adjustableColumn=True,
            columnAlign='center',
            parent=tabs,
        )

        cmds.tabLayout(
            tabs,
            edit=True,
            tabLabel=(
                (color_index_tab, "Color index"),
                (custom_color_tab, "Custom color"),
            ),
        )
        
        # Fill colorIndexTab
        cmds.setParent(color_index_tab)
        cmds.separator(style='none', h=10)
        cmds.gridLayout(
            numberOfRows=4,
            numberOfColumns=8,
            cellWidthHeight=(42,30),
        )

        # Create controllers: colorIndexButtons
        for index in range(0,32):
            # Get button background colors
            '''Range of RGB color values must be [0.0;1.0], not [0;255].'''
            background_colors=[
                utils.normalise_color_value(value)
                for value in self.maya_color_indices_dict[index]
            ]
            # Create button and append to list
            index_button=cmds.button(
                label=str(index),
                backgroundColor=background_colors,
            )
            self.color_index_controllers_list.append(index_button)

        cmds.separator(style='none', h=5, parent=color_index_tab)

        # Fill custom color tab
        cmds.setParent(custom_color_tab)
        cmds.separator(style='none', h=30)
        cmds.rowLayout(
            numberOfColumns=2,
            adjustableColumn=2,
            columnAttach=(1, 'both', 10),
        )

        self.custom_color_canvas=cmds.canvas(
            rgbValue=(0, 0, 0),
            width=60,
            height=60,
        )

        # Create controllers: hueSliders
        cmds.rowColumnLayout(
            numberOfColumns=2,
            adjustableColumn=2,
            columnAttach=(1, 'right', 10),
        )
        for hue in ['R','G','B']:
            cmds.text(hue, font='boldLabelFont', h=20)
            hue_slider=cmds.intSliderGrp(
                field=True,
                min=0,
                max=255,
                value=0,
                step=1,
            )
            self.hue_slider_controllers_list.append(hue_slider)
        
        # Create controller: resetOverridesController
        cmds.setParent(main_layout)
        self.reset_overrides_controller=cmds.button(
            label="Reset Override",
            width=120,
        )
        return
    
    def build_and_show(self):
        """Build the interface and show the window."""
        # Populate window
        self.populate()

        # Assign commands
        cmds.button(
            self.reset_overrides_controller,
            edit=True,
            command=self.reset_color_override_for_selection,
        )

        for hueSlider in self.hue_slider_controllers_list:
            cmds.intSliderGrp(hueSlider, edit=True,
                              changeCommand=self.apply_hue_sliders_values)

        for index in range(0,32):
            cmds.button(
                self.color_index_controllers_list[index], edit=True,
                command=partial(self.apply_color_index_values, index),
            )
        # Show window
        cmds.showWindow(self.window_name)
        return
    
    def apply_color_index_values(self, color_index, *_):
        """Apply the chosen color index value to the selection."""
        self.set_indexed_override_color(
            targets_list=self.get_objects_to_work_on(),
            color_index=color_index,
        )
        mutils.processIdleEvents()
        return

    def apply_hue_sliders_values(self, *_):
        """Get the current hue slider values. Use them to update the color of
        the customColorCanvas and the colorOverride of the selected objects."""
        rgb_values=list()
        for hueSlider in self.hue_slider_controllers_list:
            value=cmds.intSliderGrp(hueSlider, query=True, value=True)
            rgb_values.append(utils.normalise_color_value(value))

        # Apply RGB values
        self.update_canvas(rgb_values)
        self.set_custom_override_color(
            targets_list=self.get_objects_to_work_on(),
            rgb_values=rgb_values,
        )
        mutils.processIdleEvents()
        return
    
    def get_objects_to_work_on(self):
        """Return a list of objects to work on. Based on user's selection and
        the current value of apply_to_shapes_controller.
        """
        # Get current selection
        selection=cmds.ls(selection=True)
        # Filter selection: remove objects without an overrideColor
        filtered_list=[
            selected
            for selected in selection
            if cmds.attributeQuery('overrideEnabled', n=selected, exists=True)
        ]

        apply_to_shapes=cmds.checkBox(
            self.apply_to_shapes_controller,
            query=True,
            value=True,
        )
        if not apply_to_shapes:
            return filtered_list
        
        # apply_to_shapes requested: build list of shapes to work on
        shapes=list()
        for filtered in filtered_list:
            if 'shape' in cmds.nodeType(filtered, inherited=True):
                # Object itself is a shape
                shapes.append(filtered)
                continue
            shapes+=utils.list_shapes_under_transform(filtered)
        return shapes

    def reset_color_override_for_selection(self, *_):
        """Disable all overrideColor attributes for the selection."""
        for object_to_work_on in self.get_objects_to_work_on():
            self.reset_color_override_attribute(object_to_work_on)
        return
    
    def update_canvas(self, rgb, *_):
        """Update the color of the canvas with the given rgb values.
            Args:
                - rgb: list of three float.
                    Floats min value: 0
                    Floats max value: 1
        """
        cmds.canvas(self.custom_color_canvas, edit=True, rgbValue=rgb)
        return

    #
#