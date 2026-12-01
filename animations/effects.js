// Finite, user-initiated effects; CSS/WAAPI; no external libraries.
const SDE_EFFECTS={
'fade-up':[{opacity:0,transform:'translateY(22px)'},{opacity:1,transform:'none'}],
'fade-in':[{opacity:.1},{opacity:1}],
'slide-left':[{transform:'translateX(-35px)',opacity:.3},{transform:'none',opacity:1}],
'slide-right':[{transform:'translateX(35px)',opacity:.3},{transform:'none',opacity:1}],
'scale-pop':[{transform:'scale(.8)'},{transform:'scale(1.04)'},{transform:'none'}],
'flip-y':[{transform:'perspective(500px) rotateY(-70deg)'},{transform:'none'}],
'flip-x':[{transform:'perspective(500px) rotateX(65deg)'},{transform:'none'}],
'float':[{transform:'translateY(0)'},{transform:'translateY(-14px)'},{transform:'none'}],
'underline':[{boxShadow:'inset 0 -1px #ff793d'},{boxShadow:'inset 0 -8px #ff793d'},{boxShadow:'inset 0 -3px #ff793d'}],
'mask-reveal':[{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0 0 0)'}],
'border-glow':[{boxShadow:'0 0 0 0 #6e37ee55'},{boxShadow:'0 0 0 12px #6e37ee00'}],
'gradient-shift':[{background:'#6e37ee'},{background:'#4b238d'},{background:'#6e37ee'}],
'rotate-in':[{transform:'rotate(-8deg) scale(.9)'},{transform:'none'}],
'soft-focus':[{filter:'blur(5px)',opacity:.3},{filter:'blur(0)',opacity:1}],
'skew-reveal':[{transform:'skewX(-12deg)',opacity:.4},{transform:'none',opacity:1}]
};
function playEffect(el,id){if(!el||!SDE_EFFECTS[id]||matchMedia('(prefers-reduced-motion: reduce)').matches)return false;el.getAnimations().forEach(a=>a.cancel());el.animate(SDE_EFFECTS[id],{duration:650,easing:'ease-out',fill:'none'});return true;}
