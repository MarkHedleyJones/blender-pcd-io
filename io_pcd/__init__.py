# ##### BEGIN GPL LICENSE BLOCK #####
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; either version 2
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software Foundation,
#  Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
#
# ##### END GPL LICENSE BLOCK #####

# <pep8-80 compliant>

import os

import bpy
from bpy.props import CollectionProperty, StringProperty
from bpy.types import Operator
from bpy_extras.io_utils import ExportHelper, ImportHelper

bl_info = {
    "author": "Mark Hedley Jones",
    "blender": (2, 80, 0),
    "category": "Import-Export",
    "description": "Import and export Point Cloud Data (PCD) files as editible objects",
    "doc_url": "https://github.com/MarkHedleyJones/blender-pcd-io",
    "location": "File > Import/Export > Point Cloud Data (.pcd)",
    "name": "Point Cloud Data (PCD) format",
    "version": (1, 6, 0),
    "warning": "",
}

if "bpy" in locals():
    import importlib

    if "import_pcd" in locals():
        importlib.reload(import_pcd)
    if "export_pcd" in locals():
        importlib.reload(export_pcd)


class ImportPCD(Operator, ImportHelper):
    """Import a PCD file"""

    bl_idname = "import_mesh.pcd"
    bl_label = "Import PCD file"

    filename_ext = ".pcd"

    # Filter for file browser
    filter_glob: StringProperty(default="*.pcd", options={"HIDDEN"})

    # Required for drag-and-drop support - must have SKIP_SAVE option
    directory: StringProperty(
        name="Directory", subtype="DIR_PATH", options={"SKIP_SAVE", "HIDDEN"}
    )

    files: CollectionProperty(
        name="Files",
        description="File path used for importing the PCD file",
        type=bpy.types.OperatorFileListElement,
        options={"SKIP_SAVE", "HIDDEN"},
    )

    @classmethod
    def poll(cls, context):
        return True

    def execute(self, context):
        from . import import_pcd

        paths = []

        # Handle multiple files (drag-and-drop or file browser multi-select)
        if self.files and self.directory:
            paths = [os.path.join(self.directory, name.name) for name in self.files]
        elif self.files:
            # Fallback if directory is not set somehow
            paths = [name.name for name in self.files]
        # Handle single file (from file browser)
        elif self.filepath:
            paths.append(self.filepath)

        if not paths:
            self.report({"WARNING"}, "No files selected")
            return {"CANCELLED"}

        for path in paths:
            import_pcd.import_pcd(context, path)
            self.report({"INFO"}, f"Imported: {os.path.basename(path)}")

        context.window.cursor_set("DEFAULT")

        return {"FINISHED"}

    def invoke(self, context, event):
        # For drag-and-drop, execute immediately if we have files from drag-drop
        if self.directory and self.files:
            return self.execute(context)
        # Otherwise use the standard file browser from ImportHelper
        return super().invoke(context, event)


class ExportPCD(Operator, ExportHelper):
    """Export a PCD file"""

    bl_idname = "export_mesh.pcd"
    bl_label = "Export pcd file"

    filename_ext = ".pcd"

    filter_glob: StringProperty(default="*.pcd", options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return "MESH" in [x.type for x in context.selected_objects]

    def execute(self, context):
        from . import export_pcd

        return export_pcd.export_pcd(context, self.filepath)


# FileHandler is only available in Blender 4.1+
if bpy.app.version >= (4, 1, 0):

    class PCD_FH_import(bpy.types.FileHandler):
        """File handler for PCD drag and drop"""

        bl_idname = "PCD_FH_import"
        bl_label = "File handler for PCD import"
        bl_import_operator = "import_mesh.pcd"
        bl_file_extensions = ".pcd"

        @classmethod
        def poll_drop(cls, context):
            # Accept drops in 3D Viewport and Outliner
            # Also check if we're in object mode
            if context.area and context.area.type in {"VIEW_3D", "OUTLINER"}:
                return True
            return False


def menu_func_import(self, context):
    self.layout.operator(ImportPCD.bl_idname, text="Point Cloud Data (.pcd)")


def menu_func_export(self, context):
    self.layout.operator(ExportPCD.bl_idname, text="Point Cloud Data (.pcd)")


def register():
    bpy.utils.register_class(ImportPCD)
    bpy.utils.register_class(ExportPCD)
    # Only register FileHandler in Blender 4.1+
    if bpy.app.version >= (4, 1, 0):
        bpy.utils.register_class(PCD_FH_import)
    bpy.types.TOPBAR_MT_file_import.append(menu_func_import)
    bpy.types.TOPBAR_MT_file_export.append(menu_func_export)


def unregister():
    bpy.utils.unregister_class(ImportPCD)
    bpy.utils.unregister_class(ExportPCD)
    # Only unregister FileHandler in Blender 4.1+
    if bpy.app.version >= (4, 1, 0):
        bpy.utils.unregister_class(PCD_FH_import)
    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import)
    bpy.types.TOPBAR_MT_file_export.remove(menu_func_export)


if __name__ == "__main__":
    register()
