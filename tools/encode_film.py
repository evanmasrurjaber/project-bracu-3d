"""Turns the numbered frames into an MP4 (H.264, 30 frames per second) with Blender's built-in encoder:
blender -b --factory-startup -P tools/encode_film.py -- film-frames campus-film.mp4 [preview]      (preview: a small file for a first look)"""
import bpy, os, sys
A = sys.argv[sys.argv.index('--')+1:]; src, out = [os.path.abspath(a) for a in A[:2]]; small = 'preview' in A[2:]; files = sorted(f for f in os.listdir(src) if f.endswith('.jpg')); s = bpy.context.scene
s.sequence_editor_create(); strips = s.sequence_editor.strips if hasattr(s.sequence_editor, 'strips') else s.sequence_editor.sequences; st = strips.new_image('film', os.path.join(src, files[0]), 1, 1)
for f in files[1:]: st.elements.append(f)
s.frame_start, s.frame_end = 1, len(files); s.render.fps = 30; s.render.resolution_x, s.render.resolution_y = bpy.data.images.load(os.path.join(src, files[0])).size; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Standard'
r = s.render.image_settings
if hasattr(r, 'media_type'): r.media_type = 'VIDEO'
r.file_format = 'FFMPEG'; f = s.render.ffmpeg; f.format = 'MPEG4'; f.codec = 'H264'; f.constant_rate_factor = 'MEDIUM' if small else 'PERC_LOSSLESS'; f.ffmpeg_preset = 'GOOD'; f.gopsize = 15; f.audio_codec = 'NONE'; s.render.use_file_extension = False; s.render.filepath = out
bpy.ops.render.render(animation=True); print('written', out, len(files), 'frames')
