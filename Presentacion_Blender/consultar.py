import bpy
print([(p.identifier,str(getattr(bpy.context.scene.eevee,p.identifier))) for p in bpy.context.scene.eevee.bl_rna.properties if any(k in p.identifier for k in ['shadow','pool','ray','taa'])])
