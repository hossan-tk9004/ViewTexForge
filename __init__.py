bl_info = {
    "name": "ViewTexForge",
    "author": "OpenAI",
    "version": (1, 0, 1),
    "blender": (5, 1, 0),
    "location": "View3D > Sidebar > ViewTexForge",
    "description": "Camera-based capture tools for AI texture generation workflows",
    "category": "3D View",
}

import bpy
from .local_settings import restore_settings
from .props import VIEWTEXFORGE_PG_Settings
from .operators import VIEWTEXFORGE_OT_capture, VIEWTEXFORGE_OT_show_output_explorer
from .comfyui_operator import VIEWTEXFORGE_OT_comfyui_generate
from .texture_merge_operator import VIEWTEXFORGE_OT_texture_merge
from .execution_operator import VIEWTEXFORGE_OT_run_execution
from .comfyui_client import register_connection_monitor, unregister_connection_monitor
from .ui import VIEWTEXFORGE_PT_panel
from .preview import remove_preview_handler
from .reference_preview import clear_reference_image_preview

classes = (
    VIEWTEXFORGE_PG_Settings,
    VIEWTEXFORGE_OT_capture,
    VIEWTEXFORGE_OT_show_output_explorer,
    VIEWTEXFORGE_OT_comfyui_generate,
    VIEWTEXFORGE_OT_texture_merge,
    VIEWTEXFORGE_OT_run_execution,
    VIEWTEXFORGE_PT_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.viewtexforge_settings = bpy.props.PointerProperty(type=VIEWTEXFORGE_PG_Settings)
    bpy.app.handlers.load_post.append(restore_settings)
    bpy.app.timers.register(restore_settings)
    register_connection_monitor()


def unregister():
    unregister_connection_monitor()
    bpy.app.handlers.load_post.remove(restore_settings)
    if bpy.app.timers.is_registered(restore_settings):
        bpy.app.timers.unregister(restore_settings)
    remove_preview_handler()
    clear_reference_image_preview()
    if hasattr(bpy.types.Scene, "viewtexforge_settings"):
        del bpy.types.Scene.viewtexforge_settings
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
