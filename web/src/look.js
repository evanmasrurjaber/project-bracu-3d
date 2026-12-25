// Film look per time of day: exposure, contrast tint, vignette, focus blur
export const LOOK={
  morning:{exp:.70,sat:1.14,lift:[.004,.007,.011],gain:[1.0,1.0,1.0],vig:.42,grain:.020,bloom:.05,haze:1/5600,hi:10},
  afternoon:{exp:.70,sat:1.16,lift:[.004,.005,.006],gain:[1.0,.997,.995],vig:.44,grain:.022,bloom:.06,haze:1/5200,hi:10},
  sunset:{exp:.86,sat:1.12,lift:[.007,.006,.010],gain:[1.02,.99,.97],vig:.58,grain:.026,bloom:.10,haze:1/4200,hi:6},
  night:{exp:2.35,sat:1.08,lift:[.002,.0035,.007],gain:[1,1,1.0],vig:.62,grain:.030,bloom:.17,haze:1/5200,hi:2.3}};
export const mixLook=(a,b,t)=>{const o={};for(const k in a)o[k]=Array.isArray(a[k])?a[k].map((v,i)=>v+(b[k][i]-v)*t):a[k]+(b[k]-a[k])*t;return o};
export function applyLook(e,l){const f=e.P.final.uniforms;f.uExp.value=l.exp;f.uSat.value=l.sat;f.uVig.value=l.vig;f.uGrain.value=l.grain;f.uBloom.value=l.bloom;f.uLift.value.set(...l.lift);f.uGain.value.set(...l.gain);e.U.uHaze.value=l.haze;e.P.adapt.uniforms.uHi.value=l.hi;e.bloomTh=1.7/l.exp*.62}
