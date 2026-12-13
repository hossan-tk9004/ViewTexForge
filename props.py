import bpy
from bpy.props import (
    BoolProperty, EnumProperty, PointerProperty, StringProperty, FloatProperty,
    FloatVectorProperty, IntProperty,
)
from .local_settings import remember
from .preview import preview_settings_update



def comfyui_server_url_update(self, context):
    try:
        from .comfyui_client import request_connection_check
        self.comfyui_connection_status = 'UNKNOWN'
        self.comfyui_connection_error = ''
        request_connection_check()
    except Exception:
        pass



def comfyui_workflow_update(self, context):
    self.comfyui_workflow_status = 'UNKNOWN'
    self.comfyui_workflow_error = ''
    self.comfyui_workflow_signature = ''


def camera_poll(self, obj):
    return obj is not None and obj.type == 'CAMERA'


class VIEWTEXFORGE_PG_Settings(bpy.types.PropertyGroup):
    target_mode: EnumProperty(
        name="Render Target",
        items=[
            ('ALL_RENDERABLE', 'All Renderable', 'Use all renderable objects in the scene'),
            ('SELECTED_ONLY', 'Selected Only', 'Use only selected objects'),
        ],
        default='ALL_RENDERABLE',
        update=remember("target_mode"),
    )

    output_clay: BoolProperty(
        name="Clay",
        description="Output clay viewport image (Solid + MatCap)",
        default=True,
        update=remember("output_clay"),
    )
    output_normal: BoolProperty(
        name="Normal",
        description="Output normal image",
        default=True,
        update=remember("output_normal"),
    )
    output_depth: BoolProperty(
        name="Depth",
        description="Output depth image",
        default=True,
        update=remember("output_depth"),
    )

    output_mask: BoolProperty(
        name="Mask",
        description="Output foreground mask image",
        default=True,
        update=remember("output_mask"),
    )

    clay_render_mode: EnumProperty(
        name="Clay Render Mode",
        items=[
            ('SOLID', 'Solid Viewport', 'Output a Solid viewport clay image using MatCap'),
            ('LIT', 'Lit Clay Render', 'Output a gray clay render with lighting enabled'),
        ],
        default='LIT',
        update=remember("clay_render_mode"),
    )

    lighting_mode: EnumProperty(
        name="Lighting Mode",
        items=[
            ('EXISTING', 'Use Existing Lighting', 'Use the current scene lighting'),
            ('AUTO', 'Use Auto Lighting', 'Use an automatically generated 5-area-light rig'),
        ],
        default='AUTO',
        update=remember("lighting_mode"),
    )

    show_lighting_options: BoolProperty(
        name="Lighting Options",
        default=False,
        update=remember("show_lighting_options"),
    )

    light_power_mode: EnumProperty(
        name="Power Mode",
        description="Choose automatic light power based on target size or a manual power value",
        items=[
            ('AUTO', 'Auto', 'Automatically calculate light power from the target bounds'),
            ('MANUAL', 'Manual', 'Use the Light Power value below'),
        ],
        default='AUTO',
        update=remember("light_power_mode"),
    )

    light_power: FloatProperty(
        name="Light Power",
        description="Base power used for each auto-generated area light",
        default=1000.0,
        min=0.0,
        soft_max=100000.0,
        update=remember("light_power"),
    )

    light_exposure_front: FloatProperty(
        name="Front Exposure",
        description="Exposure used for the front auto light",
        default=6.0,
        soft_min=-10.0,
        soft_max=16.0,
        update=remember("light_exposure_front"),
    )

    light_exposure_back: FloatProperty(
        name="Back Exposure",
        description="Exposure used for the back auto light",
        default=6.0,
        soft_min=-10.0,
        soft_max=16.0,
        update=remember("light_exposure_back"),
    )

    light_exposure_left: FloatProperty(
        name="Left Exposure",
        description="Exposure used for the left auto light",
        default=6.0,
        soft_min=-10.0,
        soft_max=16.0,
        update=remember("light_exposure_left"),
    )

    light_exposure_right: FloatProperty(
        name="Right Exposure",
        description="Exposure used for the right auto light",
        default=6.0,
        soft_min=-10.0,
        soft_max=16.0,
        update=remember("light_exposure_right"),
    )

    light_exposure_top: FloatProperty(
        name="Top Exposure",
        description="Exposure used for the top auto light",
        default=8.0,
        soft_min=-10.0,
        soft_max=16.0,
        update=remember("light_exposure_top"),
    )

    light_normalize: BoolProperty(
        name="Normalize",
        description="Enable Normalize for each auto-generated area light",
        default=True,
        update=remember("light_normalize"),
    )

    light_use_shadow: BoolProperty(
        name="Cast Shadow",
        description="Enable shadow casting for each auto-generated area light",
        default=False,
        update=remember("light_use_shadow"),
    )

    light_color: FloatVectorProperty(
        name="Light Color",
        description="Color used for auto-generated lights",
        subtype='COLOR',
        size=3,
        min=0.0,
        max=1.0,
        default=(1.0, 1.0, 1.0),
        update=remember("light_color"),
    )

    keep_auto_lights_debug: BoolProperty(
        name="Keep Auto Lights (Debug)",
        description="Keep the generated auto lights in the scene after capture for inspection",
        default=False,
        update=remember("keep_auto_lights_debug"),
    )

    camera_fit_margin: FloatProperty(
        name="Camera Margin",
        description="Framing margin for Auto Cameras. Smaller values frame tighter.",
        default=1.05,
        min=1.0,
        soft_max=1.5,
        update=remember("camera_fit_margin"),
    )

    auto_camera_grid: EnumProperty(
        name="Camera Layout",
        description="Automatically generated camera count and ComfyUI tile layout",
        items=[
            ('4', '2 x 2 (4 Cameras)', 'Front / Right / Back / Left'),
            ('9', '3 x 3 (9 Cameras)', 'Front / Right / Back / Left / Top / Bottom / slightly elevated Front-Right / Front-Left / Lower-Front'),
        ],
        default='4',
        update=remember("auto_camera_grid"),
    )

    render_size_preset: EnumProperty(
        name="Qwen Size",
        description="Output size preset for Qwen image workflows",
        items=[
            ('1024', '1024 x 1024 (Recommended)', 'Recommended standard size for Qwen workflows'),
            ('1280', '1280 x 1280 (Balanced)', 'A balanced higher-detail square size'),
            ('1536', '1536 x 1536 (Detail)', 'Higher detail, heavier processing'),
        ],
        default='1024',
        update=remember("render_size_preset", preview_settings_update),
    )

    camera_mode: EnumProperty(
        name="Camera",
        items=[
            ('VIEWPORT', 'Viewport Camera', 'Use the current 3D viewport camera/view'),
            ('AUTO4', 'Auto Cameras', 'Create a supported 4 or 9 camera multi-view set'),
            ('SPECIFIED', 'Specified Camera', 'Use a specified camera object'),
        ],
        default='AUTO4',
        update=preview_settings_update,
    )

    specified_camera: PointerProperty(
        name="Specified Camera",
        type=bpy.types.Object,
        poll=camera_poll,
    )

    preview_mode: BoolProperty(
        name="Viewport Preview",
        description="Show an overlay frame for the selected output size when using Viewport Camera mode",
        default=False,
        update=preview_settings_update,
    )

    output_dir: StringProperty(
        name="Output Directory",
        subtype='DIR_PATH',
        default="//ai_texture_capture",
        update=remember("output_dir"),
    )

    comfyui_server_url: StringProperty(
        name="Server URL",
        description="Base URL of the ComfyUI server",
        default="http://127.0.0.1:8188",
        update=remember("comfyui_server_url", comfyui_server_url_update),
    )

    comfyui_connection_status: EnumProperty(
        name="Connection Status",
        items=[
            ('UNKNOWN', 'Unknown', 'Connection has not been checked yet'),
            ('CHECKING', 'Checking', 'Checking ComfyUI connection'),
            ('CONNECTED', 'Connected', 'Connected to ComfyUI'),
            ('FAILED', 'Connection Failed', 'Could not connect to ComfyUI'),
        ],
        default='UNKNOWN',
        options={'SKIP_SAVE'},
    )

    comfyui_connection_error: StringProperty(
        name="Connection Error",
        default="",
        options={'SKIP_SAVE'},
    )

    comfyui_workflow_mode: EnumProperty(
        name="Workflow",
        items=[
            ('BUILTIN', 'Built-in', 'Use the ViewTexForge bundled ComfyUI workflow'),
            ('CUSTOM', 'Custom', 'Use a custom API-format workflow JSON'),
        ],
        default='BUILTIN',
        update=remember("comfyui_workflow_mode", comfyui_workflow_update),
    )

    comfyui_workflow_path: StringProperty(
        name="Custom Workflow JSON",
        description="Optional custom ComfyUI API-format workflow JSON",
        subtype='FILE_PATH',
        default="",
        update=remember("comfyui_workflow_path", comfyui_workflow_update),
    )

    comfyui_workflow_status: EnumProperty(
        name="Workflow Status",
        items=[
            ('UNKNOWN', 'Unknown', 'Workflow has not been validated yet'),
            ('CHECKING', 'Checking', 'Validating workflow contract'),
            ('VALID', 'Valid', 'Workflow contract is valid'),
            ('ERROR', 'Workflow Error', 'Workflow contract validation failed'),
        ],
        default='UNKNOWN',
        options={'SKIP_SAVE'},
    )

    comfyui_workflow_error: StringProperty(
        name="Workflow Error",
        default="",
        options={'SKIP_SAVE'},
    )

    comfyui_workflow_signature: StringProperty(
        name="Workflow Signature",
        default="",
        options={'SKIP_SAVE'},
    )

    comfyui_reference_image: StringProperty(
        name="Reference Image",
        description="Single reference image shared by all camera views",
        subtype='FILE_PATH',
        default="",
        update=remember("comfyui_reference_image"),
    )

    comfyui_albedo_mode: BoolProperty(
        name="Albedo Mode",
        description="When enabled, ComfyUI outputs an albedo image. When disabled, it outputs a shaded image",
        default=False,
        update=remember("comfyui_albedo_mode"),
    )

    comfyui_albedo_source: EnumProperty(
        name="Albedo Source",
        description="Marigold model used for albedo generation",
        items=[
            ('APPEARANCE', 'appearance', 'Use marigold-iid-appearance'),
            ('LIGHTING', 'lighting', 'Use marigold-iid-lighting'),
        ],
        default='LIGHTING',
        update=remember("comfyui_albedo_source"),
    )

    comfyui_seed_mode: EnumProperty(
        name="Seed Mode",
        items=[
            ('FIXED', 'Fixed', 'Use the base seed as-is'),
            ('INCREMENT', 'Increment', 'Increment the base seed for each workflow batch'),
            ('RANDOM', 'Random', 'Resolve a random seed in ViewTexForge before submission'),
        ],
        default='FIXED',
        update=remember("comfyui_seed_mode"),
    )

    comfyui_base_seed: IntProperty(
        name="Base Seed",
        description="Base seed resolved by ViewTexForge and passed to ComfyUI",
        default=18,
        min=0,
        max=2147483647,
        update=remember("comfyui_base_seed"),
    )

    comfyui_is_running: BoolProperty(
        name="ComfyUI Running",
        default=False,
        options={'SKIP_SAVE'},
    )

    comfyui_progress: FloatProperty(
        name="Progress",
        subtype='PERCENTAGE',
        default=0.0,
        min=0.0,
        max=100.0,
        options={'SKIP_SAVE'},
    )

    comfyui_status_text: StringProperty(
        name="Generation Status",
        default="Idle",
        options={'SKIP_SAVE'},
    )

    comfyui_prompt_id: StringProperty(
        name="Prompt ID",
        default="",
        options={'SKIP_SAVE'},
    )

    comfyui_input_mapping_json: StringProperty(
        name="Input Mapping",
        default="",
        options={'SKIP_SAVE'},
    )

    comfyui_resolved_seed: IntProperty(
        name="Resolved Seed",
        default=0,
        min=0,
        max=2147483647,
        options={'SKIP_SAVE'},
    )


    # Collapsible UI sections. These are intentionally saved with the Scene so
    # the user's open/closed choices survive redraws and .blend reloads.
    show_capture_settings: BoolProperty(
        name="Capture Settings",
        default=False,
        update=remember("show_capture_settings"),
    )
    show_comfyui_settings: BoolProperty(
        name="ComfyUI Settings",
        default=False,
        update=remember("show_comfyui_settings"),
    )
    show_texture_merge_settings: BoolProperty(
        name="Texture Merge Settings",
        default=False,
        update=remember("show_texture_merge_settings"),
    )
    show_output_settings: BoolProperty(
        name="Output Settings",
        default=False,
        update=remember("show_output_settings"),
    )
    show_generate_options: BoolProperty(
        name="Generate Options",
        default=False,
        update=remember("show_generate_options"),
    )
    show_texture_merge_options: BoolProperty(
        name="Texture Merge Options",
        default=False,
        update=remember("show_texture_merge_options"),
    )
    show_texture_merge_advanced: BoolProperty(
        name="Advanced Merge Settings",
        default=False,
        update=remember("show_texture_merge_advanced"),
    )

    execution_mode: EnumProperty(
        name="Execution Mode",
        items=[
            ('CAPTURE_ONLY', 'Capture only', 'Capture camera source images only'),
            ('CAPTURE_COMFY', 'Capture -> ComfyUI', 'Capture images, then run ComfyUI'),
            ('FULL', 'Capture -> ComfyUI -> Texture Merge', 'Run the complete ViewTexForge pipeline'),
            ('COMFY_ONLY', 'ComfyUI only', 'Run ComfyUI using the latest valid capture'),
            ('COMFY_MERGE', 'ComfyUI -> Texture Merge', 'Run ComfyUI, then merge generated textures'),
            ('MERGE_ONLY', 'Texture Merge only', 'Merge the latest generated camera textures'),
        ],
        default='FULL',
        update=remember("execution_mode"),
    )

    capture_is_running: BoolProperty(
        name="Capture Running",
        default=False,
        options={'SKIP_SAVE'},
    )
    capture_last_result: StringProperty(
        name="Capture Last Result",
        default="IDLE",
        options={'SKIP_SAVE'},
    )
    texture_merge_is_running: BoolProperty(
        name="Texture Merge Running",
        default=False,
        options={'SKIP_SAVE'},
    )
    texture_merge_last_result: StringProperty(
        name="Texture Merge Last Result",
        default="IDLE",
        options={'SKIP_SAVE'},
    )
    execution_is_running: BoolProperty(
        name="Execution Running",
        default=False,
        options={'SKIP_SAVE'},
    )
    execution_current_stage: StringProperty(
        name="Current Stage",
        default="Idle",
        options={'SKIP_SAVE'},
    )
    execution_overall_progress: FloatProperty(
        name="Overall Progress",
        subtype='PERCENTAGE',
        default=0.0,
        min=0.0,
        max=100.0,
        options={'SKIP_SAVE'},
    )
    execution_stage_progress: FloatProperty(
        name="Stage Progress",
        subtype='PERCENTAGE',
        default=0.0,
        min=0.0,
        max=100.0,
        options={'SKIP_SAVE'},
    )
    execution_status_text: StringProperty(
        name="Status Message",
        default="Idle",
        options={'SKIP_SAVE'},
    )

    texture_merge_resolution: EnumProperty(
        name="Texture Resolution",
        items=[
            ('1024', '1024 x 1024', 'Generate 1024 square base-color textures'),
            ('2048', '2048 x 2048', 'Generate 2048 square base-color textures'),
            ('4096', '4096 x 4096', 'Generate 4096 square base-color textures'),
        ],
        default='2048',
        update=remember("texture_merge_resolution"),
    )
    texture_merge_depth_tolerance_mode: EnumProperty(
        name="Depth Tolerance",
        items=[
            ('AUTO', 'Auto', 'Derive depth tolerance from capture pixel footprint'),
            ('MANUAL', 'Manual', 'Use explicit depth tolerance values in meters'),
        ],
        default='AUTO',
        update=remember("texture_merge_depth_tolerance_mode"),
    )
    texture_merge_visibility_mode: EnumProperty(
        name="Visibility",
        description="Strict ray visibility rejects colors from geometrically occluded surfaces",
        items=[
            ('LEGACY', 'Legacy Depth', 'Use the original depth-weighted merge'),
            ('STRICT', 'Strict Ray', 'Require a matching first surface hit before color blending'),
        ],
        default='STRICT',
    )
    texture_merge_surface_sample_mode: EnumProperty(
        name="RGB Surface Check",
        items=[('OFF', 'Off', 'Use original nearest-pixel sampling'),
               ('LOCAL_NEAREST', 'Local Surface', 'Require nearest RGB pixel center to hit the same local mesh surface')],
        default='LOCAL_NEAREST',
        update=remember("texture_merge_surface_sample_mode"),
    )
    texture_merge_sample_guard_px: IntProperty(
        name="RGB Boundary Guard (capture px)", default=-1, min=-1, max=8,
        description="Silhouette and internal occlusion guard; -1 derives capture-pixel width from generation scale, 0-8 sets it explicitly",
        update=remember("texture_merge_sample_guard_px"),
    )
    texture_merge_fill_mode: EnumProperty(
        name="Small Hole Fill",
        items=[('OFF', 'Off', 'Leave unobserved UV pixels unresolved'),
               ('SMALL_HOLES', 'Constrained', 'Fill only small, local, color-consistent holes')],
        default='SMALL_HOLES',
        update=remember("texture_merge_fill_mode"),
    )
    texture_merge_fill_vertex_group: StringProperty(
        name="Fill Vertex Group", default="",
        description="Optional evaluated-mesh vertex group limiting which faces may be filled; empty uses mesh connectivity",
        update=remember("texture_merge_fill_vertex_group"),
    )
    texture_merge_fill_max_hole_texels: IntProperty(
        name="Max Hole Area", default=8, min=1, max=64,
        description="Maximum number of connected unobserved UV texels per hole",
        update=remember("texture_merge_fill_max_hole_texels"),
    )
    texture_merge_fill_max_surface_fraction: FloatProperty(
        name="Max Surface Distance", default=0.002, min=0.000001, max=0.1, precision=5,
        description="Maximum mesh-surface path length as a fraction of the target bounding-box diagonal",
        update=remember("texture_merge_fill_max_surface_fraction"),
    )
    texture_merge_fill_min_confidence: FloatProperty(
        name="Min Source Weight", default=0.05, min=0.000001, max=1.0,
        description="Minimum direct view weight permitted as a fill source",
        update=remember("texture_merge_fill_min_confidence"),
    )
    texture_merge_fill_max_color_range: FloatProperty(
        name="Max Source Color Range", default=0.18, min=0.000001, max=1.0,
        description="Reject fill when neighboring direct colors disagree by more than this sRGB range",
        update=remember("texture_merge_fill_max_color_range"),
    )
    texture_merge_depth_sigma_scale_px: FloatProperty(
        name="Depth Sigma Scale (px)",
        default=0.65,
        min=0.000001,
        update=remember("texture_merge_depth_sigma_scale_px"),
    )
    texture_merge_depth_cutoff_scale_px: FloatProperty(
        name="Depth Cutoff Scale (px)",
        default=1.70,
        min=0.000001,
        update=remember("texture_merge_depth_cutoff_scale_px"),
    )
    texture_merge_depth_sigma_m: FloatProperty(
        name="Depth Sigma (m)",
        default=0.0012,
        min=0.000000001,
        precision=6,
        update=remember("texture_merge_depth_sigma_m"),
    )
    texture_merge_depth_cutoff_m: FloatProperty(
        name="Depth Cutoff (m)",
        default=0.003,
        min=0.000000001,
        precision=6,
        update=remember("texture_merge_depth_cutoff_m"),
    )
    texture_merge_facing_exponent: FloatProperty(
        name="Facing Exponent",
        default=4.0,
        min=0.000001,
        update=remember("texture_merge_facing_exponent"),
    )
    texture_merge_face_gate_gain: FloatProperty(
        name="Face Gate Gain",
        default=12.0,
        min=0.000001,
        update=remember("texture_merge_face_gate_gain"),
    )
    texture_merge_padding_radius: IntProperty(
        name="Padding Radius",
        default=16,
        min=0,
        update=remember("texture_merge_padding_radius"),
    )
    texture_merge_png_bit_depth: EnumProperty(
        name="PNG Bit Depth",
        items=[
            ('8', '8 bit', 'Write 8-bit PNG textures'),
            ('16', '16 bit', 'Write 16-bit PNG textures'),
        ],
        default='8',
        update=remember("texture_merge_png_bit_depth"),
    )
    texture_merge_debug_output: BoolProperty(
        name="Debug Output",
        description="Write diagnostic merge images and reports",
        default=False,
        update=remember("texture_merge_debug_output"),
    )
    texture_merge_output_subdir: StringProperty(
        name="Merge Output Folder",
        description="Subfolder under Output Directory for merged textures",
        default="merged",
        update=remember("texture_merge_output_subdir"),
    )

    texture_merge_material_apply_mode: EnumProperty(
        name="Material Apply",
        description="How to apply merged textures to Blender materials after Texture Merge",
        items=[
            ('NONE', 'Do Not Apply', 'Only write merged texture files and do not modify materials'),
            ('CURRENT', 'Apply to Current Material', 'Replace the Base Color input on the current materials'),
            ('NEW', 'Apply to New Material', 'Duplicate current materials, assign them to the objects, and connect the merged Base Color'),
        ],
        default='NEW',
        update=remember("texture_merge_material_apply_mode"),
    )
