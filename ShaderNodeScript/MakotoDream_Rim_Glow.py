import bpy
import mathutils
import os
import typing


makotodream_rim_glow = bpy.data.materials.new(name = "MakotoDream Rim Glow")
if bpy.app.version < (5, 0, 0):
    makotodream_rim_glow.use_nodes = True


makotodream_rim_glow.alpha_threshold = 0.5
makotodream_rim_glow.line_priority = 0
makotodream_rim_glow.max_vertex_displacement = 0.0
makotodream_rim_glow.metallic = 0.0
makotodream_rim_glow.paint_active_slot = 0
makotodream_rim_glow.paint_clone_slot = 0
makotodream_rim_glow.pass_index = 0
makotodream_rim_glow.refraction_depth = 0.0
makotodream_rim_glow.roughness = 0.4000000059604645
makotodream_rim_glow.show_transparent_back = True
makotodream_rim_glow.specular_intensity = 0.5
makotodream_rim_glow.use_backface_culling = False
makotodream_rim_glow.use_backface_culling_lightprobe_volume = True
makotodream_rim_glow.use_backface_culling_shadow = False
makotodream_rim_glow.use_preview_world = False
makotodream_rim_glow.use_raytrace_refraction = False
makotodream_rim_glow.use_screen_refraction = False
makotodream_rim_glow.use_sss_translucency = False
makotodream_rim_glow.use_thickness_from_shadow = False
makotodream_rim_glow.use_transparency_overlap = True
makotodream_rim_glow.use_transparent_shadow = True
makotodream_rim_glow.blend_method = 'HASHED'
makotodream_rim_glow.displacement_method = 'BUMP'
makotodream_rim_glow.preview_render_type = 'SPHERE'
makotodream_rim_glow.surface_render_method = 'DITHERED'
makotodream_rim_glow.thickness_mode = 'SPHERE'
makotodream_rim_glow.volume_intersection_method = 'FAST'
makotodream_rim_glow.specular_color = (1.0, 1.0, 1.0)
makotodream_rim_glow.diffuse_color = (0.800000011920929, 0.800000011920929, 0.800000011920929, 1.0)
makotodream_rim_glow.line_color = (0.0, 0.0, 0.0, 0.0)

def shader_nodetree_node_group(node_tree_names: dict[typing.Callable, str]):
    """
    「MakotoDream Rim Glow」—— 冷暖阴影 + 边缘光 的新海诚风格材质

    核心目标：
    - 不再直接用 ColorRamp 上色，而是把它当成「蒙版 Mask」：
      控制哪一部分是冷色阴影，哪一部分是亮部/高光。
    - 利用 Layer Weight 的 Facing 输出做边缘光（Rim Light）：
      让物体边缘逆光发亮，营造 loundraw / 新海诚 那种通透的轮廓光。

    大致流程：
        Principled BSDF → Shader to RGB → Color Ramp(明暗蒙版)
        → Mix(冷暖双色，做彩色阴影)
        → Mix.001(叠加边缘光) → Material Output
    """
    shader_nodetree = makotodream_rim_glow.node_tree

    # Start with a clean node tree
    for node in shader_nodetree.nodes:
        shader_nodetree.nodes.remove(node)
    shader_nodetree.color_tag = 'NONE'
    shader_nodetree.description = ""
    shader_nodetree.default_group_node_width = 140
    # Initialize shader_nodetree nodes

    # -------------------------------------------------------------------
    # 第一阶段：获取基础光照信息（真实感的起点）
    # 用 Principled BSDF 接受场景光照，然后转成 RGB 再做「插画化」
    # -------------------------------------------------------------------
    # Node Principled BSDF
    principled_bsdf = shader_nodetree.nodes.new("ShaderNodeBsdfPrincipled")
    principled_bsdf.name = "Principled BSDF"
    principled_bsdf.distribution = 'MULTI_GGX'
    principled_bsdf.subsurface_method = 'RANDOM_WALK'
    # Base Color
    principled_bsdf.inputs[0].default_value = (0.800000011920929, 0.800000011920929, 0.800000011920929, 1.0)
    # Metallic
    principled_bsdf.inputs[1].default_value = 0.0
    # Roughness
    principled_bsdf.inputs[2].default_value = 0.5
    # IOR
    principled_bsdf.inputs[3].default_value = 1.5
    # Alpha
    principled_bsdf.inputs[4].default_value = 1.0
    # Normal
    principled_bsdf.inputs[5].default_value = (0.0, 0.0, 0.0)
    # Diffuse Roughness
    principled_bsdf.inputs[7].default_value = 0.0
    # Subsurface Weight
    principled_bsdf.inputs[8].default_value = 0.0
    # Subsurface Radius
    principled_bsdf.inputs[9].default_value = (1.0, 0.20000000298023224, 0.10000000149011612)
    # Subsurface Scale
    principled_bsdf.inputs[10].default_value = 0.05000000074505806
    # Subsurface Anisotropy
    principled_bsdf.inputs[12].default_value = 0.0
    # Specular IOR Level
    principled_bsdf.inputs[13].default_value = 0.5
    # Specular Tint
    principled_bsdf.inputs[14].default_value = (1.0, 1.0, 1.0, 1.0)
    # Anisotropic
    principled_bsdf.inputs[15].default_value = 0.0
    # Anisotropic Rotation
    principled_bsdf.inputs[16].default_value = 0.0
    # Tangent
    principled_bsdf.inputs[17].default_value = (0.0, 0.0, 0.0)
    # Transmission Weight
    principled_bsdf.inputs[18].default_value = 0.0
    # Coat Weight
    principled_bsdf.inputs[19].default_value = 0.0
    # Coat Roughness
    principled_bsdf.inputs[20].default_value = 0.029999999329447746
    # Coat IOR
    principled_bsdf.inputs[21].default_value = 1.5
    # Coat Tint
    principled_bsdf.inputs[22].default_value = (1.0, 1.0, 1.0, 1.0)
    # Coat Normal
    principled_bsdf.inputs[23].default_value = (0.0, 0.0, 0.0)
    # Sheen Weight
    principled_bsdf.inputs[24].default_value = 0.0
    # Sheen Roughness
    principled_bsdf.inputs[25].default_value = 0.5
    # Sheen Tint
    principled_bsdf.inputs[26].default_value = (1.0, 1.0, 1.0, 1.0)
    # Emission Color
    principled_bsdf.inputs[27].default_value = (1.0, 1.0, 1.0, 1.0)
    # Emission Strength
    principled_bsdf.inputs[28].default_value = 0.0
    # Thin Film Thickness
    principled_bsdf.inputs[29].default_value = 0.0
    # Thin Film IOR
    principled_bsdf.inputs[30].default_value = 1.3300000429153442

    # Node Material Output：最终输出到渲染引擎
    material_output = shader_nodetree.nodes.new("ShaderNodeOutputMaterial")
    material_output.name = "Material Output"
    material_output.is_active_output = True
    material_output.target = 'ALL'
    # Displacement
    material_output.inputs[2].default_value = (0.0, 0.0, 0.0)
    # Thickness
    material_output.inputs[3].default_value = 0.0

    # -------------------------------------------------------------------
    # 第二阶段：Shader to RGB
    # 把基于物理的着色（Shader）转换成纯颜色（RGB）
    # 这样我们就可以像在 2D 里一样用 ColorRamp 做二值化、做插画风分层
    # -------------------------------------------------------------------
    # Node Shader to RGB
    shader_to_rgb = shader_nodetree.nodes.new("ShaderNodeShaderToRGB")
    shader_to_rgb.name = "Shader to RGB"

    # -------------------------------------------------------------------
    # 第三阶段：明暗二值化蒙版（Mask）
    # 这里的 Color Ramp 不再直接决定最终颜色，而是作为「亮部/暗部」的开关
    # 黑色区域 → 阴影色；白色区域 → 亮部色
    # -------------------------------------------------------------------
    # Node Color Ramp
    color_ramp = shader_nodetree.nodes.new("ShaderNodeValToRGB")
    color_ramp.name = "Color Ramp"
    color_ramp.color_ramp.color_mode = 'RGB'
    color_ramp.color_ramp.hue_interpolation = 'NEAR'
    color_ramp.color_ramp.interpolation = 'CONSTANT'

    # Initialize color ramp elements：把默认点删掉，重新定义明暗阈值
    color_ramp.color_ramp.elements.remove(color_ramp.color_ramp.elements[0])
    color_ramp_cre_0 = color_ramp.color_ramp.elements[0]
    color_ramp_cre_0.position = 0.0
    color_ramp_cre_0.alpha = 1.0
    color_ramp_cre_0.color = (0.0, 0.0, 0.0, 1.0)

    color_ramp_cre_1 = color_ramp.color_ramp.elements.new(0.3202413022518158)
    color_ramp_cre_1.alpha = 1.0
    color_ramp_cre_1.color = (1.0, 1.0, 1.0, 1.0)


    # -------------------------------------------------------------------
    # 第四阶段：冷暖双色混合——新海诚式彩色阴影
    # 使用上面的 ColorRamp 作为 Mix 的 Factor：
    # - Factor 越接近 0：越靠近 A（阴影色）
    # - Factor 越接近 1：越靠近 B（亮部色）
    # 这样就实现了「用明暗信息在两种颜色之间插值」的效果
    # -------------------------------------------------------------------
    # Node Mix
    mix = shader_nodetree.nodes.new("ShaderNodeMix")
    mix.name = "Mix"
    mix.blend_type = 'MIX'
    mix.clamp_factor = True
    mix.clamp_result = False
    mix.data_type = 'RGBA'
    mix.factor_mode = 'UNIFORM'
    # A_Color：阴影色（Shadow Color）
    # 建议用高饱和度的冷色（蓝 / 蓝紫），营造「有空气感的阴影」
    mix.inputs[6].default_value = (0.018500223755836487, 0.1247718334197998, 0.830769956111908, 1.0)
    # B_Color：亮部色（Light Color）
    # 可以用稍暖一些的颜色，形成冷暖对比；也可以换成贴图颜色
    mix.inputs[7].default_value = (0.9911020398139954, 0.5906190276145935, 0.5906190276145935, 1.0)

    # -------------------------------------------------------------------
    # 第五阶段：边缘光（Rim Light）蒙版
    # Layer Weight 的 Facing 输出越接近 1，说明法线越正对摄像机；
    # 边缘区域 Facing 值低，通过 ColorRamp 可以单独抓住「物体轮廓」
    # -------------------------------------------------------------------
    # Node Layer Weight
    layer_weight = shader_nodetree.nodes.new("ShaderNodeLayerWeight")
    layer_weight.name = "Layer Weight"
    # Blend
    layer_weight.inputs[0].default_value = 0.5
    # Normal
    layer_weight.inputs[1].default_value = (0.0, 0.0, 0.0)

    # Node Color Ramp.001
    color_ramp_001 = shader_nodetree.nodes.new("ShaderNodeValToRGB")
    color_ramp_001.name = "Color Ramp.001"
    color_ramp_001.color_ramp.color_mode = 'RGB'
    color_ramp_001.color_ramp.hue_interpolation = 'NEAR'
    color_ramp_001.color_ramp.interpolation = 'LINEAR'

    # Initialize color ramp elements：压缩范围，只保留物体边缘为白，其余为黑
    color_ramp_001.color_ramp.elements.remove(color_ramp_001.color_ramp.elements[0])
    color_ramp_001_cre_0 = color_ramp_001.color_ramp.elements[0]
    color_ramp_001_cre_0.position = 0.10574005544185638
    color_ramp_001_cre_0.alpha = 1.0
    color_ramp_001_cre_0.color = (0.0, 0.0, 0.0, 1.0)

    color_ramp_001_cre_1 = color_ramp_001.color_ramp.elements.new(0.9456193447113037)
    color_ramp_001_cre_1.alpha = 1.0
    color_ramp_001_cre_1.color = (1.0, 1.0, 1.0, 1.0)


    # -------------------------------------------------------------------
    # 第六阶段：叠加边缘光（Rim Glow）
    # Mix.001 用来把「主色结果」和「边缘光」合成在一起：
    # - A：主色（已经做过冷暖阴影的结果）
    # - B：边缘光蒙版（一般再乘上某个发光颜色）
    # 这里用 ADD / SCREEN 之类的模式会更有「发光」感
    # -------------------------------------------------------------------
    # Node Mix.001
    mix_001 = shader_nodetree.nodes.new("ShaderNodeMix")
    mix_001.name = "Mix.001"
    mix_001.blend_type = 'ADD'
    mix_001.clamp_factor = True
    mix_001.clamp_result = False
    mix_001.data_type = 'RGBA'
    mix_001.factor_mode = 'UNIFORM'
    # Factor_Float
    mix_001.inputs[0].default_value = 0.4116021990776062

    # Set locations
    shader_nodetree.nodes["Principled BSDF"].location = (-610.8787231445312, 166.12892150878906)
    shader_nodetree.nodes["Material Output"].location = (957.6216430664062, -149.81097412109375)
    shader_nodetree.nodes["Shader to RGB"].location = (-248.50103759765625, 137.7526397705078)
    shader_nodetree.nodes["Color Ramp"].location = (-36.346317291259766, 116.34454345703125)
    shader_nodetree.nodes["Mix"].location = (299.1582946777344, 103.55066680908203)
    shader_nodetree.nodes["Layer Weight"].location = (-475.10986328125, -225.3060302734375)
    shader_nodetree.nodes["Color Ramp.001"].location = (-159.0508575439453, -203.5543975830078)
    shader_nodetree.nodes["Mix.001"].location = (606.91259765625, -152.5972442626953)

    # Set dimensions
    shader_nodetree.nodes["Principled BSDF"].width  = 240.0
    shader_nodetree.nodes["Principled BSDF"].height = 100.0

    shader_nodetree.nodes["Material Output"].width  = 140.0
    shader_nodetree.nodes["Material Output"].height = 100.0

    shader_nodetree.nodes["Shader to RGB"].width  = 140.0
    shader_nodetree.nodes["Shader to RGB"].height = 100.0

    shader_nodetree.nodes["Color Ramp"].width  = 240.0
    shader_nodetree.nodes["Color Ramp"].height = 100.0

    shader_nodetree.nodes["Mix"].width  = 140.0
    shader_nodetree.nodes["Mix"].height = 100.0

    shader_nodetree.nodes["Layer Weight"].width  = 140.0
    shader_nodetree.nodes["Layer Weight"].height = 100.0

    shader_nodetree.nodes["Color Ramp.001"].width  = 240.0
    shader_nodetree.nodes["Color Ramp.001"].height = 100.0

    shader_nodetree.nodes["Mix.001"].width  = 140.0
    shader_nodetree.nodes["Mix.001"].height = 100.0


    # Initialize shader_nodetree links

    # principled_bsdf.BSDF -> shader_to_rgb.Shader
    shader_nodetree.links.new(
        shader_nodetree.nodes["Principled BSDF"].outputs[0],
        shader_nodetree.nodes["Shader to RGB"].inputs[0]
    )
    # shader_to_rgb.Color -> color_ramp.Factor
    shader_nodetree.links.new(
        shader_nodetree.nodes["Shader to RGB"].outputs[0],
        shader_nodetree.nodes["Color Ramp"].inputs[0]
    )
    # color_ramp.Color -> mix.Factor
    shader_nodetree.links.new(
        shader_nodetree.nodes["Color Ramp"].outputs[0],
        shader_nodetree.nodes["Mix"].inputs[0]
    )
    # mix.Result -> mix_001.A
    shader_nodetree.links.new(
        shader_nodetree.nodes["Mix"].outputs[2],
        shader_nodetree.nodes["Mix.001"].inputs[6]
    )
    # mix_001.Result -> material_output.Surface
    shader_nodetree.links.new(
        shader_nodetree.nodes["Mix.001"].outputs[2],
        shader_nodetree.nodes["Material Output"].inputs[0]
    )
    # layer_weight.Facing -> color_ramp_001.Factor
    shader_nodetree.links.new(
        shader_nodetree.nodes["Layer Weight"].outputs[1],
        shader_nodetree.nodes["Color Ramp.001"].inputs[0]
    )
    # color_ramp_001.Color -> mix_001.B
    shader_nodetree.links.new(
        shader_nodetree.nodes["Color Ramp.001"].outputs[0],
        shader_nodetree.nodes["Mix.001"].inputs[7]
    )

    return shader_nodetree


if __name__ == "__main__":
    # Maps node tree creation functions to the node tree 
    # name, such that we don't recreate node trees unnecessarily
    node_tree_names : dict[typing.Callable, str] = {}

    shader_nodetree = shader_nodetree_node_group(node_tree_names)
    node_tree_names[shader_nodetree_node_group] = shader_nodetree.name

