var _v=Object.defineProperty;var yv=(t,e,n)=>e in t?_v(t,e,{enumerable:!0,configurable:!0,writable:!0,value:n}):t[e]=n;var bt=(t,e,n)=>yv(t,typeof e!="symbol"?e+"":e,n);(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))i(r);new MutationObserver(r=>{for(const s of r)if(s.type==="childList")for(const a of s.addedNodes)a.tagName==="LINK"&&a.rel==="modulepreload"&&i(a)}).observe(document,{childList:!0,subtree:!0});function n(r){const s={};return r.integrity&&(s.integrity=r.integrity),r.referrerPolicy&&(s.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?s.credentials="include":r.crossOrigin==="anonymous"?s.credentials="omit":s.credentials="same-origin",s}function i(r){if(r.ep)return;r.ep=!0;const s=n(r);fetch(r.href,s)}})();function Sv(t){return t&&t.__esModule&&Object.prototype.hasOwnProperty.call(t,"default")?t.default:t}var r0={exports:{}},Ql={},s0={exports:{}},nt={};/**
 * @license React
 * react.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var eo=Symbol.for("react.element"),Mv=Symbol.for("react.portal"),wv=Symbol.for("react.fragment"),Ev=Symbol.for("react.strict_mode"),Tv=Symbol.for("react.profiler"),bv=Symbol.for("react.provider"),Av=Symbol.for("react.context"),Cv=Symbol.for("react.forward_ref"),Rv=Symbol.for("react.suspense"),Nv=Symbol.for("react.memo"),Pv=Symbol.for("react.lazy"),kh=Symbol.iterator;function Lv(t){return t===null||typeof t!="object"?null:(t=kh&&t[kh]||t["@@iterator"],typeof t=="function"?t:null)}var a0={isMounted:function(){return!1},enqueueForceUpdate:function(){},enqueueReplaceState:function(){},enqueueSetState:function(){}},o0=Object.assign,l0={};function qs(t,e,n){this.props=t,this.context=e,this.refs=l0,this.updater=n||a0}qs.prototype.isReactComponent={};qs.prototype.setState=function(t,e){if(typeof t!="object"&&typeof t!="function"&&t!=null)throw Error("setState(...): takes an object of state variables to update or a function which returns an object of state variables.");this.updater.enqueueSetState(this,t,e,"setState")};qs.prototype.forceUpdate=function(t){this.updater.enqueueForceUpdate(this,t,"forceUpdate")};function c0(){}c0.prototype=qs.prototype;function hf(t,e,n){this.props=t,this.context=e,this.refs=l0,this.updater=n||a0}var pf=hf.prototype=new c0;pf.constructor=hf;o0(pf,qs.prototype);pf.isPureReactComponent=!0;var Oh=Array.isArray,u0=Object.prototype.hasOwnProperty,mf={current:null},d0={key:!0,ref:!0,__self:!0,__source:!0};function f0(t,e,n){var i,r={},s=null,a=null;if(e!=null)for(i in e.ref!==void 0&&(a=e.ref),e.key!==void 0&&(s=""+e.key),e)u0.call(e,i)&&!d0.hasOwnProperty(i)&&(r[i]=e[i]);var o=arguments.length-2;if(o===1)r.children=n;else if(1<o){for(var c=Array(o),l=0;l<o;l++)c[l]=arguments[l+2];r.children=c}if(t&&t.defaultProps)for(i in o=t.defaultProps,o)r[i]===void 0&&(r[i]=o[i]);return{$$typeof:eo,type:t,key:s,ref:a,props:r,_owner:mf.current}}function Dv(t,e){return{$$typeof:eo,type:t.type,key:e,ref:t.ref,props:t.props,_owner:t._owner}}function gf(t){return typeof t=="object"&&t!==null&&t.$$typeof===eo}function Iv(t){var e={"=":"=0",":":"=2"};return"$"+t.replace(/[=:]/g,function(n){return e[n]})}var Bh=/\/+/g;function Sc(t,e){return typeof t=="object"&&t!==null&&t.key!=null?Iv(""+t.key):e.toString(36)}function el(t,e,n,i,r){var s=typeof t;(s==="undefined"||s==="boolean")&&(t=null);var a=!1;if(t===null)a=!0;else switch(s){case"string":case"number":a=!0;break;case"object":switch(t.$$typeof){case eo:case Mv:a=!0}}if(a)return a=t,r=r(a),t=i===""?"."+Sc(a,0):i,Oh(r)?(n="",t!=null&&(n=t.replace(Bh,"$&/")+"/"),el(r,e,n,"",function(l){return l})):r!=null&&(gf(r)&&(r=Dv(r,n+(!r.key||a&&a.key===r.key?"":(""+r.key).replace(Bh,"$&/")+"/")+t)),e.push(r)),1;if(a=0,i=i===""?".":i+":",Oh(t))for(var o=0;o<t.length;o++){s=t[o];var c=i+Sc(s,o);a+=el(s,e,n,c,r)}else if(c=Lv(t),typeof c=="function")for(t=c.call(t),o=0;!(s=t.next()).done;)s=s.value,c=i+Sc(s,o++),a+=el(s,e,n,c,r);else if(s==="object")throw e=String(t),Error("Objects are not valid as a React child (found: "+(e==="[object Object]"?"object with keys {"+Object.keys(t).join(", ")+"}":e)+"). If you meant to render a collection of children, use an array instead.");return a}function uo(t,e,n){if(t==null)return t;var i=[],r=0;return el(t,i,"","",function(s){return e.call(n,s,r++)}),i}function Uv(t){if(t._status===-1){var e=t._result;e=e(),e.then(function(n){(t._status===0||t._status===-1)&&(t._status=1,t._result=n)},function(n){(t._status===0||t._status===-1)&&(t._status=2,t._result=n)}),t._status===-1&&(t._status=0,t._result=e)}if(t._status===1)return t._result.default;throw t._result}var ln={current:null},tl={transition:null},Fv={ReactCurrentDispatcher:ln,ReactCurrentBatchConfig:tl,ReactCurrentOwner:mf};function h0(){throw Error("act(...) is not supported in production builds of React.")}nt.Children={map:uo,forEach:function(t,e,n){uo(t,function(){e.apply(this,arguments)},n)},count:function(t){var e=0;return uo(t,function(){e++}),e},toArray:function(t){return uo(t,function(e){return e})||[]},only:function(t){if(!gf(t))throw Error("React.Children.only expected to receive a single React element child.");return t}};nt.Component=qs;nt.Fragment=wv;nt.Profiler=Tv;nt.PureComponent=hf;nt.StrictMode=Ev;nt.Suspense=Rv;nt.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED=Fv;nt.act=h0;nt.cloneElement=function(t,e,n){if(t==null)throw Error("React.cloneElement(...): The argument must be a React element, but you passed "+t+".");var i=o0({},t.props),r=t.key,s=t.ref,a=t._owner;if(e!=null){if(e.ref!==void 0&&(s=e.ref,a=mf.current),e.key!==void 0&&(r=""+e.key),t.type&&t.type.defaultProps)var o=t.type.defaultProps;for(c in e)u0.call(e,c)&&!d0.hasOwnProperty(c)&&(i[c]=e[c]===void 0&&o!==void 0?o[c]:e[c])}var c=arguments.length-2;if(c===1)i.children=n;else if(1<c){o=Array(c);for(var l=0;l<c;l++)o[l]=arguments[l+2];i.children=o}return{$$typeof:eo,type:t.type,key:r,ref:s,props:i,_owner:a}};nt.createContext=function(t){return t={$$typeof:Av,_currentValue:t,_currentValue2:t,_threadCount:0,Provider:null,Consumer:null,_defaultValue:null,_globalName:null},t.Provider={$$typeof:bv,_context:t},t.Consumer=t};nt.createElement=f0;nt.createFactory=function(t){var e=f0.bind(null,t);return e.type=t,e};nt.createRef=function(){return{current:null}};nt.forwardRef=function(t){return{$$typeof:Cv,render:t}};nt.isValidElement=gf;nt.lazy=function(t){return{$$typeof:Pv,_payload:{_status:-1,_result:t},_init:Uv}};nt.memo=function(t,e){return{$$typeof:Nv,type:t,compare:e===void 0?null:e}};nt.startTransition=function(t){var e=tl.transition;tl.transition={};try{t()}finally{tl.transition=e}};nt.unstable_act=h0;nt.useCallback=function(t,e){return ln.current.useCallback(t,e)};nt.useContext=function(t){return ln.current.useContext(t)};nt.useDebugValue=function(){};nt.useDeferredValue=function(t){return ln.current.useDeferredValue(t)};nt.useEffect=function(t,e){return ln.current.useEffect(t,e)};nt.useId=function(){return ln.current.useId()};nt.useImperativeHandle=function(t,e,n){return ln.current.useImperativeHandle(t,e,n)};nt.useInsertionEffect=function(t,e){return ln.current.useInsertionEffect(t,e)};nt.useLayoutEffect=function(t,e){return ln.current.useLayoutEffect(t,e)};nt.useMemo=function(t,e){return ln.current.useMemo(t,e)};nt.useReducer=function(t,e,n){return ln.current.useReducer(t,e,n)};nt.useRef=function(t){return ln.current.useRef(t)};nt.useState=function(t){return ln.current.useState(t)};nt.useSyncExternalStore=function(t,e,n){return ln.current.useSyncExternalStore(t,e,n)};nt.useTransition=function(){return ln.current.useTransition()};nt.version="18.3.1";s0.exports=nt;var Q=s0.exports;const p0=Sv(Q);/**
 * @license React
 * react-jsx-runtime.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var kv=Q,Ov=Symbol.for("react.element"),Bv=Symbol.for("react.fragment"),zv=Object.prototype.hasOwnProperty,Vv=kv.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED.ReactCurrentOwner,Gv={key:!0,ref:!0,__self:!0,__source:!0};function m0(t,e,n){var i,r={},s=null,a=null;n!==void 0&&(s=""+n),e.key!==void 0&&(s=""+e.key),e.ref!==void 0&&(a=e.ref);for(i in e)zv.call(e,i)&&!Gv.hasOwnProperty(i)&&(r[i]=e[i]);if(t&&t.defaultProps)for(i in e=t.defaultProps,e)r[i]===void 0&&(r[i]=e[i]);return{$$typeof:Ov,type:t,key:s,ref:a,props:r,_owner:Vv.current}}Ql.Fragment=Bv;Ql.jsx=m0;Ql.jsxs=m0;r0.exports=Ql;var g=r0.exports,Tu={},g0={exports:{}},Tn={},x0={exports:{}},v0={};/**
 * @license React
 * scheduler.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */(function(t){function e(U,X){var ee=U.length;U.push(X);e:for(;0<ee;){var ie=ee-1>>>1,oe=U[ie];if(0<r(oe,X))U[ie]=X,U[ee]=oe,ee=ie;else break e}}function n(U){return U.length===0?null:U[0]}function i(U){if(U.length===0)return null;var X=U[0],ee=U.pop();if(ee!==X){U[0]=ee;e:for(var ie=0,oe=U.length,Ve=oe>>>1;ie<Ve;){var Oe=2*(ie+1)-1,He=U[Oe],Z=Oe+1,ae=U[Z];if(0>r(He,ee))Z<oe&&0>r(ae,He)?(U[ie]=ae,U[Z]=ee,ie=Z):(U[ie]=He,U[Oe]=ee,ie=Oe);else if(Z<oe&&0>r(ae,ee))U[ie]=ae,U[Z]=ee,ie=Z;else break e}}return X}function r(U,X){var ee=U.sortIndex-X.sortIndex;return ee!==0?ee:U.id-X.id}if(typeof performance=="object"&&typeof performance.now=="function"){var s=performance;t.unstable_now=function(){return s.now()}}else{var a=Date,o=a.now();t.unstable_now=function(){return a.now()-o}}var c=[],l=[],h=1,f=null,u=3,p=!1,m=!1,y=!1,x=typeof setTimeout=="function"?setTimeout:null,d=typeof clearTimeout=="function"?clearTimeout:null,v=typeof setImmediate<"u"?setImmediate:null;typeof navigator<"u"&&navigator.scheduling!==void 0&&navigator.scheduling.isInputPending!==void 0&&navigator.scheduling.isInputPending.bind(navigator.scheduling);function w(U){for(var X=n(l);X!==null;){if(X.callback===null)i(l);else if(X.startTime<=U)i(l),X.sortIndex=X.expirationTime,e(c,X);else break;X=n(l)}}function M(U){if(y=!1,w(U),!m)if(n(c)!==null)m=!0,K(E);else{var X=n(l);X!==null&&B(M,X.startTime-U)}}function E(U,X){m=!1,y&&(y=!1,d(_),_=-1),p=!0;var ee=u;try{for(w(X),f=n(c);f!==null&&(!(f.expirationTime>X)||U&&!A());){var ie=f.callback;if(typeof ie=="function"){f.callback=null,u=f.priorityLevel;var oe=ie(f.expirationTime<=X);X=t.unstable_now(),typeof oe=="function"?f.callback=oe:f===n(c)&&i(c),w(X)}else i(c);f=n(c)}if(f!==null)var Ve=!0;else{var Oe=n(l);Oe!==null&&B(M,Oe.startTime-X),Ve=!1}return Ve}finally{f=null,u=ee,p=!1}}var T=!1,C=null,_=-1,R=5,P=-1;function A(){return!(t.unstable_now()-P<R)}function L(){if(C!==null){var U=t.unstable_now();P=U;var X=!0;try{X=C(!0,U)}finally{X?G():(T=!1,C=null)}}else T=!1}var G;if(typeof v=="function")G=function(){v(L)};else if(typeof MessageChannel<"u"){var j=new MessageChannel,k=j.port2;j.port1.onmessage=L,G=function(){k.postMessage(null)}}else G=function(){x(L,0)};function K(U){C=U,T||(T=!0,G())}function B(U,X){_=x(function(){U(t.unstable_now())},X)}t.unstable_IdlePriority=5,t.unstable_ImmediatePriority=1,t.unstable_LowPriority=4,t.unstable_NormalPriority=3,t.unstable_Profiling=null,t.unstable_UserBlockingPriority=2,t.unstable_cancelCallback=function(U){U.callback=null},t.unstable_continueExecution=function(){m||p||(m=!0,K(E))},t.unstable_forceFrameRate=function(U){0>U||125<U?console.error("forceFrameRate takes a positive int between 0 and 125, forcing frame rates higher than 125 fps is not supported"):R=0<U?Math.floor(1e3/U):5},t.unstable_getCurrentPriorityLevel=function(){return u},t.unstable_getFirstCallbackNode=function(){return n(c)},t.unstable_next=function(U){switch(u){case 1:case 2:case 3:var X=3;break;default:X=u}var ee=u;u=X;try{return U()}finally{u=ee}},t.unstable_pauseExecution=function(){},t.unstable_requestPaint=function(){},t.unstable_runWithPriority=function(U,X){switch(U){case 1:case 2:case 3:case 4:case 5:break;default:U=3}var ee=u;u=U;try{return X()}finally{u=ee}},t.unstable_scheduleCallback=function(U,X,ee){var ie=t.unstable_now();switch(typeof ee=="object"&&ee!==null?(ee=ee.delay,ee=typeof ee=="number"&&0<ee?ie+ee:ie):ee=ie,U){case 1:var oe=-1;break;case 2:oe=250;break;case 5:oe=1073741823;break;case 4:oe=1e4;break;default:oe=5e3}return oe=ee+oe,U={id:h++,callback:X,priorityLevel:U,startTime:ee,expirationTime:oe,sortIndex:-1},ee>ie?(U.sortIndex=ee,e(l,U),n(c)===null&&U===n(l)&&(y?(d(_),_=-1):y=!0,B(M,ee-ie))):(U.sortIndex=oe,e(c,U),m||p||(m=!0,K(E))),U},t.unstable_shouldYield=A,t.unstable_wrapCallback=function(U){var X=u;return function(){var ee=u;u=X;try{return U.apply(this,arguments)}finally{u=ee}}}})(v0);x0.exports=v0;var Hv=x0.exports;/**
 * @license React
 * react-dom.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var Wv=Q,En=Hv;function le(t){for(var e="https://reactjs.org/docs/error-decoder.html?invariant="+t,n=1;n<arguments.length;n++)e+="&args[]="+encodeURIComponent(arguments[n]);return"Minified React error #"+t+"; visit "+e+" for the full message or use the non-minified dev environment for full errors and additional helpful warnings."}var _0=new Set,Da={};function Xr(t,e){Us(t,e),Us(t+"Capture",e)}function Us(t,e){for(Da[t]=e,t=0;t<e.length;t++)_0.add(e[t])}var Pi=!(typeof window>"u"||typeof window.document>"u"||typeof window.document.createElement>"u"),bu=Object.prototype.hasOwnProperty,jv=/^[:A-Z_a-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD][:A-Z_a-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD\-.0-9\u00B7\u0300-\u036F\u203F-\u2040]*$/,zh={},Vh={};function Xv(t){return bu.call(Vh,t)?!0:bu.call(zh,t)?!1:jv.test(t)?Vh[t]=!0:(zh[t]=!0,!1)}function $v(t,e,n,i){if(n!==null&&n.type===0)return!1;switch(typeof e){case"function":case"symbol":return!0;case"boolean":return i?!1:n!==null?!n.acceptsBooleans:(t=t.toLowerCase().slice(0,5),t!=="data-"&&t!=="aria-");default:return!1}}function qv(t,e,n,i){if(e===null||typeof e>"u"||$v(t,e,n,i))return!0;if(i)return!1;if(n!==null)switch(n.type){case 3:return!e;case 4:return e===!1;case 5:return isNaN(e);case 6:return isNaN(e)||1>e}return!1}function cn(t,e,n,i,r,s,a){this.acceptsBooleans=e===2||e===3||e===4,this.attributeName=i,this.attributeNamespace=r,this.mustUseProperty=n,this.propertyName=t,this.type=e,this.sanitizeURL=s,this.removeEmptyString=a}var Xt={};"children dangerouslySetInnerHTML defaultValue defaultChecked innerHTML suppressContentEditableWarning suppressHydrationWarning style".split(" ").forEach(function(t){Xt[t]=new cn(t,0,!1,t,null,!1,!1)});[["acceptCharset","accept-charset"],["className","class"],["htmlFor","for"],["httpEquiv","http-equiv"]].forEach(function(t){var e=t[0];Xt[e]=new cn(e,1,!1,t[1],null,!1,!1)});["contentEditable","draggable","spellCheck","value"].forEach(function(t){Xt[t]=new cn(t,2,!1,t.toLowerCase(),null,!1,!1)});["autoReverse","externalResourcesRequired","focusable","preserveAlpha"].forEach(function(t){Xt[t]=new cn(t,2,!1,t,null,!1,!1)});"allowFullScreen async autoFocus autoPlay controls default defer disabled disablePictureInPicture disableRemotePlayback formNoValidate hidden loop noModule noValidate open playsInline readOnly required reversed scoped seamless itemScope".split(" ").forEach(function(t){Xt[t]=new cn(t,3,!1,t.toLowerCase(),null,!1,!1)});["checked","multiple","muted","selected"].forEach(function(t){Xt[t]=new cn(t,3,!0,t,null,!1,!1)});["capture","download"].forEach(function(t){Xt[t]=new cn(t,4,!1,t,null,!1,!1)});["cols","rows","size","span"].forEach(function(t){Xt[t]=new cn(t,6,!1,t,null,!1,!1)});["rowSpan","start"].forEach(function(t){Xt[t]=new cn(t,5,!1,t.toLowerCase(),null,!1,!1)});var xf=/[\-:]([a-z])/g;function vf(t){return t[1].toUpperCase()}"accent-height alignment-baseline arabic-form baseline-shift cap-height clip-path clip-rule color-interpolation color-interpolation-filters color-profile color-rendering dominant-baseline enable-background fill-opacity fill-rule flood-color flood-opacity font-family font-size font-size-adjust font-stretch font-style font-variant font-weight glyph-name glyph-orientation-horizontal glyph-orientation-vertical horiz-adv-x horiz-origin-x image-rendering letter-spacing lighting-color marker-end marker-mid marker-start overline-position overline-thickness paint-order panose-1 pointer-events rendering-intent shape-rendering stop-color stop-opacity strikethrough-position strikethrough-thickness stroke-dasharray stroke-dashoffset stroke-linecap stroke-linejoin stroke-miterlimit stroke-opacity stroke-width text-anchor text-decoration text-rendering underline-position underline-thickness unicode-bidi unicode-range units-per-em v-alphabetic v-hanging v-ideographic v-mathematical vector-effect vert-adv-y vert-origin-x vert-origin-y word-spacing writing-mode xmlns:xlink x-height".split(" ").forEach(function(t){var e=t.replace(xf,vf);Xt[e]=new cn(e,1,!1,t,null,!1,!1)});"xlink:actuate xlink:arcrole xlink:role xlink:show xlink:title xlink:type".split(" ").forEach(function(t){var e=t.replace(xf,vf);Xt[e]=new cn(e,1,!1,t,"http://www.w3.org/1999/xlink",!1,!1)});["xml:base","xml:lang","xml:space"].forEach(function(t){var e=t.replace(xf,vf);Xt[e]=new cn(e,1,!1,t,"http://www.w3.org/XML/1998/namespace",!1,!1)});["tabIndex","crossOrigin"].forEach(function(t){Xt[t]=new cn(t,1,!1,t.toLowerCase(),null,!1,!1)});Xt.xlinkHref=new cn("xlinkHref",1,!1,"xlink:href","http://www.w3.org/1999/xlink",!0,!1);["src","href","action","formAction"].forEach(function(t){Xt[t]=new cn(t,1,!1,t.toLowerCase(),null,!0,!0)});function _f(t,e,n,i){var r=Xt.hasOwnProperty(e)?Xt[e]:null;(r!==null?r.type!==0:i||!(2<e.length)||e[0]!=="o"&&e[0]!=="O"||e[1]!=="n"&&e[1]!=="N")&&(qv(e,n,r,i)&&(n=null),i||r===null?Xv(e)&&(n===null?t.removeAttribute(e):t.setAttribute(e,""+n)):r.mustUseProperty?t[r.propertyName]=n===null?r.type===3?!1:"":n:(e=r.attributeName,i=r.attributeNamespace,n===null?t.removeAttribute(e):(r=r.type,n=r===3||r===4&&n===!0?"":""+n,i?t.setAttributeNS(i,e,n):t.setAttribute(e,n))))}var Oi=Wv.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED,fo=Symbol.for("react.element"),hs=Symbol.for("react.portal"),ps=Symbol.for("react.fragment"),yf=Symbol.for("react.strict_mode"),Au=Symbol.for("react.profiler"),y0=Symbol.for("react.provider"),S0=Symbol.for("react.context"),Sf=Symbol.for("react.forward_ref"),Cu=Symbol.for("react.suspense"),Ru=Symbol.for("react.suspense_list"),Mf=Symbol.for("react.memo"),Yi=Symbol.for("react.lazy"),M0=Symbol.for("react.offscreen"),Gh=Symbol.iterator;function ea(t){return t===null||typeof t!="object"?null:(t=Gh&&t[Gh]||t["@@iterator"],typeof t=="function"?t:null)}var wt=Object.assign,Mc;function ma(t){if(Mc===void 0)try{throw Error()}catch(n){var e=n.stack.trim().match(/\n( *(at )?)/);Mc=e&&e[1]||""}return`
`+Mc+t}var wc=!1;function Ec(t,e){if(!t||wc)return"";wc=!0;var n=Error.prepareStackTrace;Error.prepareStackTrace=void 0;try{if(e)if(e=function(){throw Error()},Object.defineProperty(e.prototype,"props",{set:function(){throw Error()}}),typeof Reflect=="object"&&Reflect.construct){try{Reflect.construct(e,[])}catch(l){var i=l}Reflect.construct(t,[],e)}else{try{e.call()}catch(l){i=l}t.call(e.prototype)}else{try{throw Error()}catch(l){i=l}t()}}catch(l){if(l&&i&&typeof l.stack=="string"){for(var r=l.stack.split(`
`),s=i.stack.split(`
`),a=r.length-1,o=s.length-1;1<=a&&0<=o&&r[a]!==s[o];)o--;for(;1<=a&&0<=o;a--,o--)if(r[a]!==s[o]){if(a!==1||o!==1)do if(a--,o--,0>o||r[a]!==s[o]){var c=`
`+r[a].replace(" at new "," at ");return t.displayName&&c.includes("<anonymous>")&&(c=c.replace("<anonymous>",t.displayName)),c}while(1<=a&&0<=o);break}}}finally{wc=!1,Error.prepareStackTrace=n}return(t=t?t.displayName||t.name:"")?ma(t):""}function Yv(t){switch(t.tag){case 5:return ma(t.type);case 16:return ma("Lazy");case 13:return ma("Suspense");case 19:return ma("SuspenseList");case 0:case 2:case 15:return t=Ec(t.type,!1),t;case 11:return t=Ec(t.type.render,!1),t;case 1:return t=Ec(t.type,!0),t;default:return""}}function Nu(t){if(t==null)return null;if(typeof t=="function")return t.displayName||t.name||null;if(typeof t=="string")return t;switch(t){case ps:return"Fragment";case hs:return"Portal";case Au:return"Profiler";case yf:return"StrictMode";case Cu:return"Suspense";case Ru:return"SuspenseList"}if(typeof t=="object")switch(t.$$typeof){case S0:return(t.displayName||"Context")+".Consumer";case y0:return(t._context.displayName||"Context")+".Provider";case Sf:var e=t.render;return t=t.displayName,t||(t=e.displayName||e.name||"",t=t!==""?"ForwardRef("+t+")":"ForwardRef"),t;case Mf:return e=t.displayName||null,e!==null?e:Nu(t.type)||"Memo";case Yi:e=t._payload,t=t._init;try{return Nu(t(e))}catch{}}return null}function Kv(t){var e=t.type;switch(t.tag){case 24:return"Cache";case 9:return(e.displayName||"Context")+".Consumer";case 10:return(e._context.displayName||"Context")+".Provider";case 18:return"DehydratedFragment";case 11:return t=e.render,t=t.displayName||t.name||"",e.displayName||(t!==""?"ForwardRef("+t+")":"ForwardRef");case 7:return"Fragment";case 5:return e;case 4:return"Portal";case 3:return"Root";case 6:return"Text";case 16:return Nu(e);case 8:return e===yf?"StrictMode":"Mode";case 22:return"Offscreen";case 12:return"Profiler";case 21:return"Scope";case 13:return"Suspense";case 19:return"SuspenseList";case 25:return"TracingMarker";case 1:case 0:case 17:case 2:case 14:case 15:if(typeof e=="function")return e.displayName||e.name||null;if(typeof e=="string")return e}return null}function fr(t){switch(typeof t){case"boolean":case"number":case"string":case"undefined":return t;case"object":return t;default:return""}}function w0(t){var e=t.type;return(t=t.nodeName)&&t.toLowerCase()==="input"&&(e==="checkbox"||e==="radio")}function Zv(t){var e=w0(t)?"checked":"value",n=Object.getOwnPropertyDescriptor(t.constructor.prototype,e),i=""+t[e];if(!t.hasOwnProperty(e)&&typeof n<"u"&&typeof n.get=="function"&&typeof n.set=="function"){var r=n.get,s=n.set;return Object.defineProperty(t,e,{configurable:!0,get:function(){return r.call(this)},set:function(a){i=""+a,s.call(this,a)}}),Object.defineProperty(t,e,{enumerable:n.enumerable}),{getValue:function(){return i},setValue:function(a){i=""+a},stopTracking:function(){t._valueTracker=null,delete t[e]}}}}function ho(t){t._valueTracker||(t._valueTracker=Zv(t))}function E0(t){if(!t)return!1;var e=t._valueTracker;if(!e)return!0;var n=e.getValue(),i="";return t&&(i=w0(t)?t.checked?"true":"false":t.value),t=i,t!==n?(e.setValue(t),!0):!1}function _l(t){if(t=t||(typeof document<"u"?document:void 0),typeof t>"u")return null;try{return t.activeElement||t.body}catch{return t.body}}function Pu(t,e){var n=e.checked;return wt({},e,{defaultChecked:void 0,defaultValue:void 0,value:void 0,checked:n??t._wrapperState.initialChecked})}function Hh(t,e){var n=e.defaultValue==null?"":e.defaultValue,i=e.checked!=null?e.checked:e.defaultChecked;n=fr(e.value!=null?e.value:n),t._wrapperState={initialChecked:i,initialValue:n,controlled:e.type==="checkbox"||e.type==="radio"?e.checked!=null:e.value!=null}}function T0(t,e){e=e.checked,e!=null&&_f(t,"checked",e,!1)}function Lu(t,e){T0(t,e);var n=fr(e.value),i=e.type;if(n!=null)i==="number"?(n===0&&t.value===""||t.value!=n)&&(t.value=""+n):t.value!==""+n&&(t.value=""+n);else if(i==="submit"||i==="reset"){t.removeAttribute("value");return}e.hasOwnProperty("value")?Du(t,e.type,n):e.hasOwnProperty("defaultValue")&&Du(t,e.type,fr(e.defaultValue)),e.checked==null&&e.defaultChecked!=null&&(t.defaultChecked=!!e.defaultChecked)}function Wh(t,e,n){if(e.hasOwnProperty("value")||e.hasOwnProperty("defaultValue")){var i=e.type;if(!(i!=="submit"&&i!=="reset"||e.value!==void 0&&e.value!==null))return;e=""+t._wrapperState.initialValue,n||e===t.value||(t.value=e),t.defaultValue=e}n=t.name,n!==""&&(t.name=""),t.defaultChecked=!!t._wrapperState.initialChecked,n!==""&&(t.name=n)}function Du(t,e,n){(e!=="number"||_l(t.ownerDocument)!==t)&&(n==null?t.defaultValue=""+t._wrapperState.initialValue:t.defaultValue!==""+n&&(t.defaultValue=""+n))}var ga=Array.isArray;function bs(t,e,n,i){if(t=t.options,e){e={};for(var r=0;r<n.length;r++)e["$"+n[r]]=!0;for(n=0;n<t.length;n++)r=e.hasOwnProperty("$"+t[n].value),t[n].selected!==r&&(t[n].selected=r),r&&i&&(t[n].defaultSelected=!0)}else{for(n=""+fr(n),e=null,r=0;r<t.length;r++){if(t[r].value===n){t[r].selected=!0,i&&(t[r].defaultSelected=!0);return}e!==null||t[r].disabled||(e=t[r])}e!==null&&(e.selected=!0)}}function Iu(t,e){if(e.dangerouslySetInnerHTML!=null)throw Error(le(91));return wt({},e,{value:void 0,defaultValue:void 0,children:""+t._wrapperState.initialValue})}function jh(t,e){var n=e.value;if(n==null){if(n=e.children,e=e.defaultValue,n!=null){if(e!=null)throw Error(le(92));if(ga(n)){if(1<n.length)throw Error(le(93));n=n[0]}e=n}e==null&&(e=""),n=e}t._wrapperState={initialValue:fr(n)}}function b0(t,e){var n=fr(e.value),i=fr(e.defaultValue);n!=null&&(n=""+n,n!==t.value&&(t.value=n),e.defaultValue==null&&t.defaultValue!==n&&(t.defaultValue=n)),i!=null&&(t.defaultValue=""+i)}function Xh(t){var e=t.textContent;e===t._wrapperState.initialValue&&e!==""&&e!==null&&(t.value=e)}function A0(t){switch(t){case"svg":return"http://www.w3.org/2000/svg";case"math":return"http://www.w3.org/1998/Math/MathML";default:return"http://www.w3.org/1999/xhtml"}}function Uu(t,e){return t==null||t==="http://www.w3.org/1999/xhtml"?A0(e):t==="http://www.w3.org/2000/svg"&&e==="foreignObject"?"http://www.w3.org/1999/xhtml":t}var po,C0=function(t){return typeof MSApp<"u"&&MSApp.execUnsafeLocalFunction?function(e,n,i,r){MSApp.execUnsafeLocalFunction(function(){return t(e,n,i,r)})}:t}(function(t,e){if(t.namespaceURI!=="http://www.w3.org/2000/svg"||"innerHTML"in t)t.innerHTML=e;else{for(po=po||document.createElement("div"),po.innerHTML="<svg>"+e.valueOf().toString()+"</svg>",e=po.firstChild;t.firstChild;)t.removeChild(t.firstChild);for(;e.firstChild;)t.appendChild(e.firstChild)}});function Ia(t,e){if(e){var n=t.firstChild;if(n&&n===t.lastChild&&n.nodeType===3){n.nodeValue=e;return}}t.textContent=e}var Sa={animationIterationCount:!0,aspectRatio:!0,borderImageOutset:!0,borderImageSlice:!0,borderImageWidth:!0,boxFlex:!0,boxFlexGroup:!0,boxOrdinalGroup:!0,columnCount:!0,columns:!0,flex:!0,flexGrow:!0,flexPositive:!0,flexShrink:!0,flexNegative:!0,flexOrder:!0,gridArea:!0,gridRow:!0,gridRowEnd:!0,gridRowSpan:!0,gridRowStart:!0,gridColumn:!0,gridColumnEnd:!0,gridColumnSpan:!0,gridColumnStart:!0,fontWeight:!0,lineClamp:!0,lineHeight:!0,opacity:!0,order:!0,orphans:!0,tabSize:!0,widows:!0,zIndex:!0,zoom:!0,fillOpacity:!0,floodOpacity:!0,stopOpacity:!0,strokeDasharray:!0,strokeDashoffset:!0,strokeMiterlimit:!0,strokeOpacity:!0,strokeWidth:!0},Qv=["Webkit","ms","Moz","O"];Object.keys(Sa).forEach(function(t){Qv.forEach(function(e){e=e+t.charAt(0).toUpperCase()+t.substring(1),Sa[e]=Sa[t]})});function R0(t,e,n){return e==null||typeof e=="boolean"||e===""?"":n||typeof e!="number"||e===0||Sa.hasOwnProperty(t)&&Sa[t]?(""+e).trim():e+"px"}function N0(t,e){t=t.style;for(var n in e)if(e.hasOwnProperty(n)){var i=n.indexOf("--")===0,r=R0(n,e[n],i);n==="float"&&(n="cssFloat"),i?t.setProperty(n,r):t[n]=r}}var Jv=wt({menuitem:!0},{area:!0,base:!0,br:!0,col:!0,embed:!0,hr:!0,img:!0,input:!0,keygen:!0,link:!0,meta:!0,param:!0,source:!0,track:!0,wbr:!0});function Fu(t,e){if(e){if(Jv[t]&&(e.children!=null||e.dangerouslySetInnerHTML!=null))throw Error(le(137,t));if(e.dangerouslySetInnerHTML!=null){if(e.children!=null)throw Error(le(60));if(typeof e.dangerouslySetInnerHTML!="object"||!("__html"in e.dangerouslySetInnerHTML))throw Error(le(61))}if(e.style!=null&&typeof e.style!="object")throw Error(le(62))}}function ku(t,e){if(t.indexOf("-")===-1)return typeof e.is=="string";switch(t){case"annotation-xml":case"color-profile":case"font-face":case"font-face-src":case"font-face-uri":case"font-face-format":case"font-face-name":case"missing-glyph":return!1;default:return!0}}var Ou=null;function wf(t){return t=t.target||t.srcElement||window,t.correspondingUseElement&&(t=t.correspondingUseElement),t.nodeType===3?t.parentNode:t}var Bu=null,As=null,Cs=null;function $h(t){if(t=io(t)){if(typeof Bu!="function")throw Error(le(280));var e=t.stateNode;e&&(e=ic(e),Bu(t.stateNode,t.type,e))}}function P0(t){As?Cs?Cs.push(t):Cs=[t]:As=t}function L0(){if(As){var t=As,e=Cs;if(Cs=As=null,$h(t),e)for(t=0;t<e.length;t++)$h(e[t])}}function D0(t,e){return t(e)}function I0(){}var Tc=!1;function U0(t,e,n){if(Tc)return t(e,n);Tc=!0;try{return D0(t,e,n)}finally{Tc=!1,(As!==null||Cs!==null)&&(I0(),L0())}}function Ua(t,e){var n=t.stateNode;if(n===null)return null;var i=ic(n);if(i===null)return null;n=i[e];e:switch(e){case"onClick":case"onClickCapture":case"onDoubleClick":case"onDoubleClickCapture":case"onMouseDown":case"onMouseDownCapture":case"onMouseMove":case"onMouseMoveCapture":case"onMouseUp":case"onMouseUpCapture":case"onMouseEnter":(i=!i.disabled)||(t=t.type,i=!(t==="button"||t==="input"||t==="select"||t==="textarea")),t=!i;break e;default:t=!1}if(t)return null;if(n&&typeof n!="function")throw Error(le(231,e,typeof n));return n}var zu=!1;if(Pi)try{var ta={};Object.defineProperty(ta,"passive",{get:function(){zu=!0}}),window.addEventListener("test",ta,ta),window.removeEventListener("test",ta,ta)}catch{zu=!1}function e_(t,e,n,i,r,s,a,o,c){var l=Array.prototype.slice.call(arguments,3);try{e.apply(n,l)}catch(h){this.onError(h)}}var Ma=!1,yl=null,Sl=!1,Vu=null,t_={onError:function(t){Ma=!0,yl=t}};function n_(t,e,n,i,r,s,a,o,c){Ma=!1,yl=null,e_.apply(t_,arguments)}function i_(t,e,n,i,r,s,a,o,c){if(n_.apply(this,arguments),Ma){if(Ma){var l=yl;Ma=!1,yl=null}else throw Error(le(198));Sl||(Sl=!0,Vu=l)}}function $r(t){var e=t,n=t;if(t.alternate)for(;e.return;)e=e.return;else{t=e;do e=t,e.flags&4098&&(n=e.return),t=e.return;while(t)}return e.tag===3?n:null}function F0(t){if(t.tag===13){var e=t.memoizedState;if(e===null&&(t=t.alternate,t!==null&&(e=t.memoizedState)),e!==null)return e.dehydrated}return null}function qh(t){if($r(t)!==t)throw Error(le(188))}function r_(t){var e=t.alternate;if(!e){if(e=$r(t),e===null)throw Error(le(188));return e!==t?null:t}for(var n=t,i=e;;){var r=n.return;if(r===null)break;var s=r.alternate;if(s===null){if(i=r.return,i!==null){n=i;continue}break}if(r.child===s.child){for(s=r.child;s;){if(s===n)return qh(r),t;if(s===i)return qh(r),e;s=s.sibling}throw Error(le(188))}if(n.return!==i.return)n=r,i=s;else{for(var a=!1,o=r.child;o;){if(o===n){a=!0,n=r,i=s;break}if(o===i){a=!0,i=r,n=s;break}o=o.sibling}if(!a){for(o=s.child;o;){if(o===n){a=!0,n=s,i=r;break}if(o===i){a=!0,i=s,n=r;break}o=o.sibling}if(!a)throw Error(le(189))}}if(n.alternate!==i)throw Error(le(190))}if(n.tag!==3)throw Error(le(188));return n.stateNode.current===n?t:e}function k0(t){return t=r_(t),t!==null?O0(t):null}function O0(t){if(t.tag===5||t.tag===6)return t;for(t=t.child;t!==null;){var e=O0(t);if(e!==null)return e;t=t.sibling}return null}var B0=En.unstable_scheduleCallback,Yh=En.unstable_cancelCallback,s_=En.unstable_shouldYield,a_=En.unstable_requestPaint,Pt=En.unstable_now,o_=En.unstable_getCurrentPriorityLevel,Ef=En.unstable_ImmediatePriority,z0=En.unstable_UserBlockingPriority,Ml=En.unstable_NormalPriority,l_=En.unstable_LowPriority,V0=En.unstable_IdlePriority,Jl=null,fi=null;function c_(t){if(fi&&typeof fi.onCommitFiberRoot=="function")try{fi.onCommitFiberRoot(Jl,t,void 0,(t.current.flags&128)===128)}catch{}}var Kn=Math.clz32?Math.clz32:f_,u_=Math.log,d_=Math.LN2;function f_(t){return t>>>=0,t===0?32:31-(u_(t)/d_|0)|0}var mo=64,go=4194304;function xa(t){switch(t&-t){case 1:return 1;case 2:return 2;case 4:return 4;case 8:return 8;case 16:return 16;case 32:return 32;case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:return t&4194240;case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:return t&130023424;case 134217728:return 134217728;case 268435456:return 268435456;case 536870912:return 536870912;case 1073741824:return 1073741824;default:return t}}function wl(t,e){var n=t.pendingLanes;if(n===0)return 0;var i=0,r=t.suspendedLanes,s=t.pingedLanes,a=n&268435455;if(a!==0){var o=a&~r;o!==0?i=xa(o):(s&=a,s!==0&&(i=xa(s)))}else a=n&~r,a!==0?i=xa(a):s!==0&&(i=xa(s));if(i===0)return 0;if(e!==0&&e!==i&&!(e&r)&&(r=i&-i,s=e&-e,r>=s||r===16&&(s&4194240)!==0))return e;if(i&4&&(i|=n&16),e=t.entangledLanes,e!==0)for(t=t.entanglements,e&=i;0<e;)n=31-Kn(e),r=1<<n,i|=t[n],e&=~r;return i}function h_(t,e){switch(t){case 1:case 2:case 4:return e+250;case 8:case 16:case 32:case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:return e+5e3;case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:return-1;case 134217728:case 268435456:case 536870912:case 1073741824:return-1;default:return-1}}function p_(t,e){for(var n=t.suspendedLanes,i=t.pingedLanes,r=t.expirationTimes,s=t.pendingLanes;0<s;){var a=31-Kn(s),o=1<<a,c=r[a];c===-1?(!(o&n)||o&i)&&(r[a]=h_(o,e)):c<=e&&(t.expiredLanes|=o),s&=~o}}function Gu(t){return t=t.pendingLanes&-1073741825,t!==0?t:t&1073741824?1073741824:0}function G0(){var t=mo;return mo<<=1,!(mo&4194240)&&(mo=64),t}function bc(t){for(var e=[],n=0;31>n;n++)e.push(t);return e}function to(t,e,n){t.pendingLanes|=e,e!==536870912&&(t.suspendedLanes=0,t.pingedLanes=0),t=t.eventTimes,e=31-Kn(e),t[e]=n}function m_(t,e){var n=t.pendingLanes&~e;t.pendingLanes=e,t.suspendedLanes=0,t.pingedLanes=0,t.expiredLanes&=e,t.mutableReadLanes&=e,t.entangledLanes&=e,e=t.entanglements;var i=t.eventTimes;for(t=t.expirationTimes;0<n;){var r=31-Kn(n),s=1<<r;e[r]=0,i[r]=-1,t[r]=-1,n&=~s}}function Tf(t,e){var n=t.entangledLanes|=e;for(t=t.entanglements;n;){var i=31-Kn(n),r=1<<i;r&e|t[i]&e&&(t[i]|=e),n&=~r}}var dt=0;function H0(t){return t&=-t,1<t?4<t?t&268435455?16:536870912:4:1}var W0,bf,j0,X0,$0,Hu=!1,xo=[],rr=null,sr=null,ar=null,Fa=new Map,ka=new Map,Qi=[],g_="mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset submit".split(" ");function Kh(t,e){switch(t){case"focusin":case"focusout":rr=null;break;case"dragenter":case"dragleave":sr=null;break;case"mouseover":case"mouseout":ar=null;break;case"pointerover":case"pointerout":Fa.delete(e.pointerId);break;case"gotpointercapture":case"lostpointercapture":ka.delete(e.pointerId)}}function na(t,e,n,i,r,s){return t===null||t.nativeEvent!==s?(t={blockedOn:e,domEventName:n,eventSystemFlags:i,nativeEvent:s,targetContainers:[r]},e!==null&&(e=io(e),e!==null&&bf(e)),t):(t.eventSystemFlags|=i,e=t.targetContainers,r!==null&&e.indexOf(r)===-1&&e.push(r),t)}function x_(t,e,n,i,r){switch(e){case"focusin":return rr=na(rr,t,e,n,i,r),!0;case"dragenter":return sr=na(sr,t,e,n,i,r),!0;case"mouseover":return ar=na(ar,t,e,n,i,r),!0;case"pointerover":var s=r.pointerId;return Fa.set(s,na(Fa.get(s)||null,t,e,n,i,r)),!0;case"gotpointercapture":return s=r.pointerId,ka.set(s,na(ka.get(s)||null,t,e,n,i,r)),!0}return!1}function q0(t){var e=Nr(t.target);if(e!==null){var n=$r(e);if(n!==null){if(e=n.tag,e===13){if(e=F0(n),e!==null){t.blockedOn=e,$0(t.priority,function(){j0(n)});return}}else if(e===3&&n.stateNode.current.memoizedState.isDehydrated){t.blockedOn=n.tag===3?n.stateNode.containerInfo:null;return}}}t.blockedOn=null}function nl(t){if(t.blockedOn!==null)return!1;for(var e=t.targetContainers;0<e.length;){var n=Wu(t.domEventName,t.eventSystemFlags,e[0],t.nativeEvent);if(n===null){n=t.nativeEvent;var i=new n.constructor(n.type,n);Ou=i,n.target.dispatchEvent(i),Ou=null}else return e=io(n),e!==null&&bf(e),t.blockedOn=n,!1;e.shift()}return!0}function Zh(t,e,n){nl(t)&&n.delete(e)}function v_(){Hu=!1,rr!==null&&nl(rr)&&(rr=null),sr!==null&&nl(sr)&&(sr=null),ar!==null&&nl(ar)&&(ar=null),Fa.forEach(Zh),ka.forEach(Zh)}function ia(t,e){t.blockedOn===e&&(t.blockedOn=null,Hu||(Hu=!0,En.unstable_scheduleCallback(En.unstable_NormalPriority,v_)))}function Oa(t){function e(r){return ia(r,t)}if(0<xo.length){ia(xo[0],t);for(var n=1;n<xo.length;n++){var i=xo[n];i.blockedOn===t&&(i.blockedOn=null)}}for(rr!==null&&ia(rr,t),sr!==null&&ia(sr,t),ar!==null&&ia(ar,t),Fa.forEach(e),ka.forEach(e),n=0;n<Qi.length;n++)i=Qi[n],i.blockedOn===t&&(i.blockedOn=null);for(;0<Qi.length&&(n=Qi[0],n.blockedOn===null);)q0(n),n.blockedOn===null&&Qi.shift()}var Rs=Oi.ReactCurrentBatchConfig,El=!0;function __(t,e,n,i){var r=dt,s=Rs.transition;Rs.transition=null;try{dt=1,Af(t,e,n,i)}finally{dt=r,Rs.transition=s}}function y_(t,e,n,i){var r=dt,s=Rs.transition;Rs.transition=null;try{dt=4,Af(t,e,n,i)}finally{dt=r,Rs.transition=s}}function Af(t,e,n,i){if(El){var r=Wu(t,e,n,i);if(r===null)Fc(t,e,i,Tl,n),Kh(t,i);else if(x_(r,t,e,n,i))i.stopPropagation();else if(Kh(t,i),e&4&&-1<g_.indexOf(t)){for(;r!==null;){var s=io(r);if(s!==null&&W0(s),s=Wu(t,e,n,i),s===null&&Fc(t,e,i,Tl,n),s===r)break;r=s}r!==null&&i.stopPropagation()}else Fc(t,e,i,null,n)}}var Tl=null;function Wu(t,e,n,i){if(Tl=null,t=wf(i),t=Nr(t),t!==null)if(e=$r(t),e===null)t=null;else if(n=e.tag,n===13){if(t=F0(e),t!==null)return t;t=null}else if(n===3){if(e.stateNode.current.memoizedState.isDehydrated)return e.tag===3?e.stateNode.containerInfo:null;t=null}else e!==t&&(t=null);return Tl=t,null}function Y0(t){switch(t){case"cancel":case"click":case"close":case"contextmenu":case"copy":case"cut":case"auxclick":case"dblclick":case"dragend":case"dragstart":case"drop":case"focusin":case"focusout":case"input":case"invalid":case"keydown":case"keypress":case"keyup":case"mousedown":case"mouseup":case"paste":case"pause":case"play":case"pointercancel":case"pointerdown":case"pointerup":case"ratechange":case"reset":case"resize":case"seeked":case"submit":case"touchcancel":case"touchend":case"touchstart":case"volumechange":case"change":case"selectionchange":case"textInput":case"compositionstart":case"compositionend":case"compositionupdate":case"beforeblur":case"afterblur":case"beforeinput":case"blur":case"fullscreenchange":case"focus":case"hashchange":case"popstate":case"select":case"selectstart":return 1;case"drag":case"dragenter":case"dragexit":case"dragleave":case"dragover":case"mousemove":case"mouseout":case"mouseover":case"pointermove":case"pointerout":case"pointerover":case"scroll":case"toggle":case"touchmove":case"wheel":case"mouseenter":case"mouseleave":case"pointerenter":case"pointerleave":return 4;case"message":switch(o_()){case Ef:return 1;case z0:return 4;case Ml:case l_:return 16;case V0:return 536870912;default:return 16}default:return 16}}var tr=null,Cf=null,il=null;function K0(){if(il)return il;var t,e=Cf,n=e.length,i,r="value"in tr?tr.value:tr.textContent,s=r.length;for(t=0;t<n&&e[t]===r[t];t++);var a=n-t;for(i=1;i<=a&&e[n-i]===r[s-i];i++);return il=r.slice(t,1<i?1-i:void 0)}function rl(t){var e=t.keyCode;return"charCode"in t?(t=t.charCode,t===0&&e===13&&(t=13)):t=e,t===10&&(t=13),32<=t||t===13?t:0}function vo(){return!0}function Qh(){return!1}function bn(t){function e(n,i,r,s,a){this._reactName=n,this._targetInst=r,this.type=i,this.nativeEvent=s,this.target=a,this.currentTarget=null;for(var o in t)t.hasOwnProperty(o)&&(n=t[o],this[o]=n?n(s):s[o]);return this.isDefaultPrevented=(s.defaultPrevented!=null?s.defaultPrevented:s.returnValue===!1)?vo:Qh,this.isPropagationStopped=Qh,this}return wt(e.prototype,{preventDefault:function(){this.defaultPrevented=!0;var n=this.nativeEvent;n&&(n.preventDefault?n.preventDefault():typeof n.returnValue!="unknown"&&(n.returnValue=!1),this.isDefaultPrevented=vo)},stopPropagation:function(){var n=this.nativeEvent;n&&(n.stopPropagation?n.stopPropagation():typeof n.cancelBubble!="unknown"&&(n.cancelBubble=!0),this.isPropagationStopped=vo)},persist:function(){},isPersistent:vo}),e}var Ys={eventPhase:0,bubbles:0,cancelable:0,timeStamp:function(t){return t.timeStamp||Date.now()},defaultPrevented:0,isTrusted:0},Rf=bn(Ys),no=wt({},Ys,{view:0,detail:0}),S_=bn(no),Ac,Cc,ra,ec=wt({},no,{screenX:0,screenY:0,clientX:0,clientY:0,pageX:0,pageY:0,ctrlKey:0,shiftKey:0,altKey:0,metaKey:0,getModifierState:Nf,button:0,buttons:0,relatedTarget:function(t){return t.relatedTarget===void 0?t.fromElement===t.srcElement?t.toElement:t.fromElement:t.relatedTarget},movementX:function(t){return"movementX"in t?t.movementX:(t!==ra&&(ra&&t.type==="mousemove"?(Ac=t.screenX-ra.screenX,Cc=t.screenY-ra.screenY):Cc=Ac=0,ra=t),Ac)},movementY:function(t){return"movementY"in t?t.movementY:Cc}}),Jh=bn(ec),M_=wt({},ec,{dataTransfer:0}),w_=bn(M_),E_=wt({},no,{relatedTarget:0}),Rc=bn(E_),T_=wt({},Ys,{animationName:0,elapsedTime:0,pseudoElement:0}),b_=bn(T_),A_=wt({},Ys,{clipboardData:function(t){return"clipboardData"in t?t.clipboardData:window.clipboardData}}),C_=bn(A_),R_=wt({},Ys,{data:0}),ep=bn(R_),N_={Esc:"Escape",Spacebar:" ",Left:"ArrowLeft",Up:"ArrowUp",Right:"ArrowRight",Down:"ArrowDown",Del:"Delete",Win:"OS",Menu:"ContextMenu",Apps:"ContextMenu",Scroll:"ScrollLock",MozPrintableKey:"Unidentified"},P_={8:"Backspace",9:"Tab",12:"Clear",13:"Enter",16:"Shift",17:"Control",18:"Alt",19:"Pause",20:"CapsLock",27:"Escape",32:" ",33:"PageUp",34:"PageDown",35:"End",36:"Home",37:"ArrowLeft",38:"ArrowUp",39:"ArrowRight",40:"ArrowDown",45:"Insert",46:"Delete",112:"F1",113:"F2",114:"F3",115:"F4",116:"F5",117:"F6",118:"F7",119:"F8",120:"F9",121:"F10",122:"F11",123:"F12",144:"NumLock",145:"ScrollLock",224:"Meta"},L_={Alt:"altKey",Control:"ctrlKey",Meta:"metaKey",Shift:"shiftKey"};function D_(t){var e=this.nativeEvent;return e.getModifierState?e.getModifierState(t):(t=L_[t])?!!e[t]:!1}function Nf(){return D_}var I_=wt({},no,{key:function(t){if(t.key){var e=N_[t.key]||t.key;if(e!=="Unidentified")return e}return t.type==="keypress"?(t=rl(t),t===13?"Enter":String.fromCharCode(t)):t.type==="keydown"||t.type==="keyup"?P_[t.keyCode]||"Unidentified":""},code:0,location:0,ctrlKey:0,shiftKey:0,altKey:0,metaKey:0,repeat:0,locale:0,getModifierState:Nf,charCode:function(t){return t.type==="keypress"?rl(t):0},keyCode:function(t){return t.type==="keydown"||t.type==="keyup"?t.keyCode:0},which:function(t){return t.type==="keypress"?rl(t):t.type==="keydown"||t.type==="keyup"?t.keyCode:0}}),U_=bn(I_),F_=wt({},ec,{pointerId:0,width:0,height:0,pressure:0,tangentialPressure:0,tiltX:0,tiltY:0,twist:0,pointerType:0,isPrimary:0}),tp=bn(F_),k_=wt({},no,{touches:0,targetTouches:0,changedTouches:0,altKey:0,metaKey:0,ctrlKey:0,shiftKey:0,getModifierState:Nf}),O_=bn(k_),B_=wt({},Ys,{propertyName:0,elapsedTime:0,pseudoElement:0}),z_=bn(B_),V_=wt({},ec,{deltaX:function(t){return"deltaX"in t?t.deltaX:"wheelDeltaX"in t?-t.wheelDeltaX:0},deltaY:function(t){return"deltaY"in t?t.deltaY:"wheelDeltaY"in t?-t.wheelDeltaY:"wheelDelta"in t?-t.wheelDelta:0},deltaZ:0,deltaMode:0}),G_=bn(V_),H_=[9,13,27,32],Pf=Pi&&"CompositionEvent"in window,wa=null;Pi&&"documentMode"in document&&(wa=document.documentMode);var W_=Pi&&"TextEvent"in window&&!wa,Z0=Pi&&(!Pf||wa&&8<wa&&11>=wa),np=" ",ip=!1;function Q0(t,e){switch(t){case"keyup":return H_.indexOf(e.keyCode)!==-1;case"keydown":return e.keyCode!==229;case"keypress":case"mousedown":case"focusout":return!0;default:return!1}}function J0(t){return t=t.detail,typeof t=="object"&&"data"in t?t.data:null}var ms=!1;function j_(t,e){switch(t){case"compositionend":return J0(e);case"keypress":return e.which!==32?null:(ip=!0,np);case"textInput":return t=e.data,t===np&&ip?null:t;default:return null}}function X_(t,e){if(ms)return t==="compositionend"||!Pf&&Q0(t,e)?(t=K0(),il=Cf=tr=null,ms=!1,t):null;switch(t){case"paste":return null;case"keypress":if(!(e.ctrlKey||e.altKey||e.metaKey)||e.ctrlKey&&e.altKey){if(e.char&&1<e.char.length)return e.char;if(e.which)return String.fromCharCode(e.which)}return null;case"compositionend":return Z0&&e.locale!=="ko"?null:e.data;default:return null}}var $_={color:!0,date:!0,datetime:!0,"datetime-local":!0,email:!0,month:!0,number:!0,password:!0,range:!0,search:!0,tel:!0,text:!0,time:!0,url:!0,week:!0};function rp(t){var e=t&&t.nodeName&&t.nodeName.toLowerCase();return e==="input"?!!$_[t.type]:e==="textarea"}function eg(t,e,n,i){P0(i),e=bl(e,"onChange"),0<e.length&&(n=new Rf("onChange","change",null,n,i),t.push({event:n,listeners:e}))}var Ea=null,Ba=null;function q_(t){dg(t,0)}function tc(t){var e=vs(t);if(E0(e))return t}function Y_(t,e){if(t==="change")return e}var tg=!1;if(Pi){var Nc;if(Pi){var Pc="oninput"in document;if(!Pc){var sp=document.createElement("div");sp.setAttribute("oninput","return;"),Pc=typeof sp.oninput=="function"}Nc=Pc}else Nc=!1;tg=Nc&&(!document.documentMode||9<document.documentMode)}function ap(){Ea&&(Ea.detachEvent("onpropertychange",ng),Ba=Ea=null)}function ng(t){if(t.propertyName==="value"&&tc(Ba)){var e=[];eg(e,Ba,t,wf(t)),U0(q_,e)}}function K_(t,e,n){t==="focusin"?(ap(),Ea=e,Ba=n,Ea.attachEvent("onpropertychange",ng)):t==="focusout"&&ap()}function Z_(t){if(t==="selectionchange"||t==="keyup"||t==="keydown")return tc(Ba)}function Q_(t,e){if(t==="click")return tc(e)}function J_(t,e){if(t==="input"||t==="change")return tc(e)}function ey(t,e){return t===e&&(t!==0||1/t===1/e)||t!==t&&e!==e}var Jn=typeof Object.is=="function"?Object.is:ey;function za(t,e){if(Jn(t,e))return!0;if(typeof t!="object"||t===null||typeof e!="object"||e===null)return!1;var n=Object.keys(t),i=Object.keys(e);if(n.length!==i.length)return!1;for(i=0;i<n.length;i++){var r=n[i];if(!bu.call(e,r)||!Jn(t[r],e[r]))return!1}return!0}function op(t){for(;t&&t.firstChild;)t=t.firstChild;return t}function lp(t,e){var n=op(t);t=0;for(var i;n;){if(n.nodeType===3){if(i=t+n.textContent.length,t<=e&&i>=e)return{node:n,offset:e-t};t=i}e:{for(;n;){if(n.nextSibling){n=n.nextSibling;break e}n=n.parentNode}n=void 0}n=op(n)}}function ig(t,e){return t&&e?t===e?!0:t&&t.nodeType===3?!1:e&&e.nodeType===3?ig(t,e.parentNode):"contains"in t?t.contains(e):t.compareDocumentPosition?!!(t.compareDocumentPosition(e)&16):!1:!1}function rg(){for(var t=window,e=_l();e instanceof t.HTMLIFrameElement;){try{var n=typeof e.contentWindow.location.href=="string"}catch{n=!1}if(n)t=e.contentWindow;else break;e=_l(t.document)}return e}function Lf(t){var e=t&&t.nodeName&&t.nodeName.toLowerCase();return e&&(e==="input"&&(t.type==="text"||t.type==="search"||t.type==="tel"||t.type==="url"||t.type==="password")||e==="textarea"||t.contentEditable==="true")}function ty(t){var e=rg(),n=t.focusedElem,i=t.selectionRange;if(e!==n&&n&&n.ownerDocument&&ig(n.ownerDocument.documentElement,n)){if(i!==null&&Lf(n)){if(e=i.start,t=i.end,t===void 0&&(t=e),"selectionStart"in n)n.selectionStart=e,n.selectionEnd=Math.min(t,n.value.length);else if(t=(e=n.ownerDocument||document)&&e.defaultView||window,t.getSelection){t=t.getSelection();var r=n.textContent.length,s=Math.min(i.start,r);i=i.end===void 0?s:Math.min(i.end,r),!t.extend&&s>i&&(r=i,i=s,s=r),r=lp(n,s);var a=lp(n,i);r&&a&&(t.rangeCount!==1||t.anchorNode!==r.node||t.anchorOffset!==r.offset||t.focusNode!==a.node||t.focusOffset!==a.offset)&&(e=e.createRange(),e.setStart(r.node,r.offset),t.removeAllRanges(),s>i?(t.addRange(e),t.extend(a.node,a.offset)):(e.setEnd(a.node,a.offset),t.addRange(e)))}}for(e=[],t=n;t=t.parentNode;)t.nodeType===1&&e.push({element:t,left:t.scrollLeft,top:t.scrollTop});for(typeof n.focus=="function"&&n.focus(),n=0;n<e.length;n++)t=e[n],t.element.scrollLeft=t.left,t.element.scrollTop=t.top}}var ny=Pi&&"documentMode"in document&&11>=document.documentMode,gs=null,ju=null,Ta=null,Xu=!1;function cp(t,e,n){var i=n.window===n?n.document:n.nodeType===9?n:n.ownerDocument;Xu||gs==null||gs!==_l(i)||(i=gs,"selectionStart"in i&&Lf(i)?i={start:i.selectionStart,end:i.selectionEnd}:(i=(i.ownerDocument&&i.ownerDocument.defaultView||window).getSelection(),i={anchorNode:i.anchorNode,anchorOffset:i.anchorOffset,focusNode:i.focusNode,focusOffset:i.focusOffset}),Ta&&za(Ta,i)||(Ta=i,i=bl(ju,"onSelect"),0<i.length&&(e=new Rf("onSelect","select",null,e,n),t.push({event:e,listeners:i}),e.target=gs)))}function _o(t,e){var n={};return n[t.toLowerCase()]=e.toLowerCase(),n["Webkit"+t]="webkit"+e,n["Moz"+t]="moz"+e,n}var xs={animationend:_o("Animation","AnimationEnd"),animationiteration:_o("Animation","AnimationIteration"),animationstart:_o("Animation","AnimationStart"),transitionend:_o("Transition","TransitionEnd")},Lc={},sg={};Pi&&(sg=document.createElement("div").style,"AnimationEvent"in window||(delete xs.animationend.animation,delete xs.animationiteration.animation,delete xs.animationstart.animation),"TransitionEvent"in window||delete xs.transitionend.transition);function nc(t){if(Lc[t])return Lc[t];if(!xs[t])return t;var e=xs[t],n;for(n in e)if(e.hasOwnProperty(n)&&n in sg)return Lc[t]=e[n];return t}var ag=nc("animationend"),og=nc("animationiteration"),lg=nc("animationstart"),cg=nc("transitionend"),ug=new Map,up="abort auxClick cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(" ");function gr(t,e){ug.set(t,e),Xr(e,[t])}for(var Dc=0;Dc<up.length;Dc++){var Ic=up[Dc],iy=Ic.toLowerCase(),ry=Ic[0].toUpperCase()+Ic.slice(1);gr(iy,"on"+ry)}gr(ag,"onAnimationEnd");gr(og,"onAnimationIteration");gr(lg,"onAnimationStart");gr("dblclick","onDoubleClick");gr("focusin","onFocus");gr("focusout","onBlur");gr(cg,"onTransitionEnd");Us("onMouseEnter",["mouseout","mouseover"]);Us("onMouseLeave",["mouseout","mouseover"]);Us("onPointerEnter",["pointerout","pointerover"]);Us("onPointerLeave",["pointerout","pointerover"]);Xr("onChange","change click focusin focusout input keydown keyup selectionchange".split(" "));Xr("onSelect","focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(" "));Xr("onBeforeInput",["compositionend","keypress","textInput","paste"]);Xr("onCompositionEnd","compositionend focusout keydown keypress keyup mousedown".split(" "));Xr("onCompositionStart","compositionstart focusout keydown keypress keyup mousedown".split(" "));Xr("onCompositionUpdate","compositionupdate focusout keydown keypress keyup mousedown".split(" "));var va="abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(" "),sy=new Set("cancel close invalid load scroll toggle".split(" ").concat(va));function dp(t,e,n){var i=t.type||"unknown-event";t.currentTarget=n,i_(i,e,void 0,t),t.currentTarget=null}function dg(t,e){e=(e&4)!==0;for(var n=0;n<t.length;n++){var i=t[n],r=i.event;i=i.listeners;e:{var s=void 0;if(e)for(var a=i.length-1;0<=a;a--){var o=i[a],c=o.instance,l=o.currentTarget;if(o=o.listener,c!==s&&r.isPropagationStopped())break e;dp(r,o,l),s=c}else for(a=0;a<i.length;a++){if(o=i[a],c=o.instance,l=o.currentTarget,o=o.listener,c!==s&&r.isPropagationStopped())break e;dp(r,o,l),s=c}}}if(Sl)throw t=Vu,Sl=!1,Vu=null,t}function vt(t,e){var n=e[Zu];n===void 0&&(n=e[Zu]=new Set);var i=t+"__bubble";n.has(i)||(fg(e,t,2,!1),n.add(i))}function Uc(t,e,n){var i=0;e&&(i|=4),fg(n,t,i,e)}var yo="_reactListening"+Math.random().toString(36).slice(2);function Va(t){if(!t[yo]){t[yo]=!0,_0.forEach(function(n){n!=="selectionchange"&&(sy.has(n)||Uc(n,!1,t),Uc(n,!0,t))});var e=t.nodeType===9?t:t.ownerDocument;e===null||e[yo]||(e[yo]=!0,Uc("selectionchange",!1,e))}}function fg(t,e,n,i){switch(Y0(e)){case 1:var r=__;break;case 4:r=y_;break;default:r=Af}n=r.bind(null,e,n,t),r=void 0,!zu||e!=="touchstart"&&e!=="touchmove"&&e!=="wheel"||(r=!0),i?r!==void 0?t.addEventListener(e,n,{capture:!0,passive:r}):t.addEventListener(e,n,!0):r!==void 0?t.addEventListener(e,n,{passive:r}):t.addEventListener(e,n,!1)}function Fc(t,e,n,i,r){var s=i;if(!(e&1)&&!(e&2)&&i!==null)e:for(;;){if(i===null)return;var a=i.tag;if(a===3||a===4){var o=i.stateNode.containerInfo;if(o===r||o.nodeType===8&&o.parentNode===r)break;if(a===4)for(a=i.return;a!==null;){var c=a.tag;if((c===3||c===4)&&(c=a.stateNode.containerInfo,c===r||c.nodeType===8&&c.parentNode===r))return;a=a.return}for(;o!==null;){if(a=Nr(o),a===null)return;if(c=a.tag,c===5||c===6){i=s=a;continue e}o=o.parentNode}}i=i.return}U0(function(){var l=s,h=wf(n),f=[];e:{var u=ug.get(t);if(u!==void 0){var p=Rf,m=t;switch(t){case"keypress":if(rl(n)===0)break e;case"keydown":case"keyup":p=U_;break;case"focusin":m="focus",p=Rc;break;case"focusout":m="blur",p=Rc;break;case"beforeblur":case"afterblur":p=Rc;break;case"click":if(n.button===2)break e;case"auxclick":case"dblclick":case"mousedown":case"mousemove":case"mouseup":case"mouseout":case"mouseover":case"contextmenu":p=Jh;break;case"drag":case"dragend":case"dragenter":case"dragexit":case"dragleave":case"dragover":case"dragstart":case"drop":p=w_;break;case"touchcancel":case"touchend":case"touchmove":case"touchstart":p=O_;break;case ag:case og:case lg:p=b_;break;case cg:p=z_;break;case"scroll":p=S_;break;case"wheel":p=G_;break;case"copy":case"cut":case"paste":p=C_;break;case"gotpointercapture":case"lostpointercapture":case"pointercancel":case"pointerdown":case"pointermove":case"pointerout":case"pointerover":case"pointerup":p=tp}var y=(e&4)!==0,x=!y&&t==="scroll",d=y?u!==null?u+"Capture":null:u;y=[];for(var v=l,w;v!==null;){w=v;var M=w.stateNode;if(w.tag===5&&M!==null&&(w=M,d!==null&&(M=Ua(v,d),M!=null&&y.push(Ga(v,M,w)))),x)break;v=v.return}0<y.length&&(u=new p(u,m,null,n,h),f.push({event:u,listeners:y}))}}if(!(e&7)){e:{if(u=t==="mouseover"||t==="pointerover",p=t==="mouseout"||t==="pointerout",u&&n!==Ou&&(m=n.relatedTarget||n.fromElement)&&(Nr(m)||m[Li]))break e;if((p||u)&&(u=h.window===h?h:(u=h.ownerDocument)?u.defaultView||u.parentWindow:window,p?(m=n.relatedTarget||n.toElement,p=l,m=m?Nr(m):null,m!==null&&(x=$r(m),m!==x||m.tag!==5&&m.tag!==6)&&(m=null)):(p=null,m=l),p!==m)){if(y=Jh,M="onMouseLeave",d="onMouseEnter",v="mouse",(t==="pointerout"||t==="pointerover")&&(y=tp,M="onPointerLeave",d="onPointerEnter",v="pointer"),x=p==null?u:vs(p),w=m==null?u:vs(m),u=new y(M,v+"leave",p,n,h),u.target=x,u.relatedTarget=w,M=null,Nr(h)===l&&(y=new y(d,v+"enter",m,n,h),y.target=w,y.relatedTarget=x,M=y),x=M,p&&m)t:{for(y=p,d=m,v=0,w=y;w;w=Zr(w))v++;for(w=0,M=d;M;M=Zr(M))w++;for(;0<v-w;)y=Zr(y),v--;for(;0<w-v;)d=Zr(d),w--;for(;v--;){if(y===d||d!==null&&y===d.alternate)break t;y=Zr(y),d=Zr(d)}y=null}else y=null;p!==null&&fp(f,u,p,y,!1),m!==null&&x!==null&&fp(f,x,m,y,!0)}}e:{if(u=l?vs(l):window,p=u.nodeName&&u.nodeName.toLowerCase(),p==="select"||p==="input"&&u.type==="file")var E=Y_;else if(rp(u))if(tg)E=J_;else{E=Z_;var T=K_}else(p=u.nodeName)&&p.toLowerCase()==="input"&&(u.type==="checkbox"||u.type==="radio")&&(E=Q_);if(E&&(E=E(t,l))){eg(f,E,n,h);break e}T&&T(t,u,l),t==="focusout"&&(T=u._wrapperState)&&T.controlled&&u.type==="number"&&Du(u,"number",u.value)}switch(T=l?vs(l):window,t){case"focusin":(rp(T)||T.contentEditable==="true")&&(gs=T,ju=l,Ta=null);break;case"focusout":Ta=ju=gs=null;break;case"mousedown":Xu=!0;break;case"contextmenu":case"mouseup":case"dragend":Xu=!1,cp(f,n,h);break;case"selectionchange":if(ny)break;case"keydown":case"keyup":cp(f,n,h)}var C;if(Pf)e:{switch(t){case"compositionstart":var _="onCompositionStart";break e;case"compositionend":_="onCompositionEnd";break e;case"compositionupdate":_="onCompositionUpdate";break e}_=void 0}else ms?Q0(t,n)&&(_="onCompositionEnd"):t==="keydown"&&n.keyCode===229&&(_="onCompositionStart");_&&(Z0&&n.locale!=="ko"&&(ms||_!=="onCompositionStart"?_==="onCompositionEnd"&&ms&&(C=K0()):(tr=h,Cf="value"in tr?tr.value:tr.textContent,ms=!0)),T=bl(l,_),0<T.length&&(_=new ep(_,t,null,n,h),f.push({event:_,listeners:T}),C?_.data=C:(C=J0(n),C!==null&&(_.data=C)))),(C=W_?j_(t,n):X_(t,n))&&(l=bl(l,"onBeforeInput"),0<l.length&&(h=new ep("onBeforeInput","beforeinput",null,n,h),f.push({event:h,listeners:l}),h.data=C))}dg(f,e)})}function Ga(t,e,n){return{instance:t,listener:e,currentTarget:n}}function bl(t,e){for(var n=e+"Capture",i=[];t!==null;){var r=t,s=r.stateNode;r.tag===5&&s!==null&&(r=s,s=Ua(t,n),s!=null&&i.unshift(Ga(t,s,r)),s=Ua(t,e),s!=null&&i.push(Ga(t,s,r))),t=t.return}return i}function Zr(t){if(t===null)return null;do t=t.return;while(t&&t.tag!==5);return t||null}function fp(t,e,n,i,r){for(var s=e._reactName,a=[];n!==null&&n!==i;){var o=n,c=o.alternate,l=o.stateNode;if(c!==null&&c===i)break;o.tag===5&&l!==null&&(o=l,r?(c=Ua(n,s),c!=null&&a.unshift(Ga(n,c,o))):r||(c=Ua(n,s),c!=null&&a.push(Ga(n,c,o)))),n=n.return}a.length!==0&&t.push({event:e,listeners:a})}var ay=/\r\n?/g,oy=/\u0000|\uFFFD/g;function hp(t){return(typeof t=="string"?t:""+t).replace(ay,`
`).replace(oy,"")}function So(t,e,n){if(e=hp(e),hp(t)!==e&&n)throw Error(le(425))}function Al(){}var $u=null,qu=null;function Yu(t,e){return t==="textarea"||t==="noscript"||typeof e.children=="string"||typeof e.children=="number"||typeof e.dangerouslySetInnerHTML=="object"&&e.dangerouslySetInnerHTML!==null&&e.dangerouslySetInnerHTML.__html!=null}var Ku=typeof setTimeout=="function"?setTimeout:void 0,ly=typeof clearTimeout=="function"?clearTimeout:void 0,pp=typeof Promise=="function"?Promise:void 0,cy=typeof queueMicrotask=="function"?queueMicrotask:typeof pp<"u"?function(t){return pp.resolve(null).then(t).catch(uy)}:Ku;function uy(t){setTimeout(function(){throw t})}function kc(t,e){var n=e,i=0;do{var r=n.nextSibling;if(t.removeChild(n),r&&r.nodeType===8)if(n=r.data,n==="/$"){if(i===0){t.removeChild(r),Oa(e);return}i--}else n!=="$"&&n!=="$?"&&n!=="$!"||i++;n=r}while(n);Oa(e)}function or(t){for(;t!=null;t=t.nextSibling){var e=t.nodeType;if(e===1||e===3)break;if(e===8){if(e=t.data,e==="$"||e==="$!"||e==="$?")break;if(e==="/$")return null}}return t}function mp(t){t=t.previousSibling;for(var e=0;t;){if(t.nodeType===8){var n=t.data;if(n==="$"||n==="$!"||n==="$?"){if(e===0)return t;e--}else n==="/$"&&e++}t=t.previousSibling}return null}var Ks=Math.random().toString(36).slice(2),li="__reactFiber$"+Ks,Ha="__reactProps$"+Ks,Li="__reactContainer$"+Ks,Zu="__reactEvents$"+Ks,dy="__reactListeners$"+Ks,fy="__reactHandles$"+Ks;function Nr(t){var e=t[li];if(e)return e;for(var n=t.parentNode;n;){if(e=n[Li]||n[li]){if(n=e.alternate,e.child!==null||n!==null&&n.child!==null)for(t=mp(t);t!==null;){if(n=t[li])return n;t=mp(t)}return e}t=n,n=t.parentNode}return null}function io(t){return t=t[li]||t[Li],!t||t.tag!==5&&t.tag!==6&&t.tag!==13&&t.tag!==3?null:t}function vs(t){if(t.tag===5||t.tag===6)return t.stateNode;throw Error(le(33))}function ic(t){return t[Ha]||null}var Qu=[],_s=-1;function xr(t){return{current:t}}function _t(t){0>_s||(t.current=Qu[_s],Qu[_s]=null,_s--)}function xt(t,e){_s++,Qu[_s]=t.current,t.current=e}var hr={},en=xr(hr),fn=xr(!1),kr=hr;function Fs(t,e){var n=t.type.contextTypes;if(!n)return hr;var i=t.stateNode;if(i&&i.__reactInternalMemoizedUnmaskedChildContext===e)return i.__reactInternalMemoizedMaskedChildContext;var r={},s;for(s in n)r[s]=e[s];return i&&(t=t.stateNode,t.__reactInternalMemoizedUnmaskedChildContext=e,t.__reactInternalMemoizedMaskedChildContext=r),r}function hn(t){return t=t.childContextTypes,t!=null}function Cl(){_t(fn),_t(en)}function gp(t,e,n){if(en.current!==hr)throw Error(le(168));xt(en,e),xt(fn,n)}function hg(t,e,n){var i=t.stateNode;if(e=e.childContextTypes,typeof i.getChildContext!="function")return n;i=i.getChildContext();for(var r in i)if(!(r in e))throw Error(le(108,Kv(t)||"Unknown",r));return wt({},n,i)}function Rl(t){return t=(t=t.stateNode)&&t.__reactInternalMemoizedMergedChildContext||hr,kr=en.current,xt(en,t),xt(fn,fn.current),!0}function xp(t,e,n){var i=t.stateNode;if(!i)throw Error(le(169));n?(t=hg(t,e,kr),i.__reactInternalMemoizedMergedChildContext=t,_t(fn),_t(en),xt(en,t)):_t(fn),xt(fn,n)}var Ei=null,rc=!1,Oc=!1;function pg(t){Ei===null?Ei=[t]:Ei.push(t)}function hy(t){rc=!0,pg(t)}function vr(){if(!Oc&&Ei!==null){Oc=!0;var t=0,e=dt;try{var n=Ei;for(dt=1;t<n.length;t++){var i=n[t];do i=i(!0);while(i!==null)}Ei=null,rc=!1}catch(r){throw Ei!==null&&(Ei=Ei.slice(t+1)),B0(Ef,vr),r}finally{dt=e,Oc=!1}}return null}var ys=[],Ss=0,Nl=null,Pl=0,Pn=[],Ln=0,Or=null,Ti=1,bi="";function Er(t,e){ys[Ss++]=Pl,ys[Ss++]=Nl,Nl=t,Pl=e}function mg(t,e,n){Pn[Ln++]=Ti,Pn[Ln++]=bi,Pn[Ln++]=Or,Or=t;var i=Ti;t=bi;var r=32-Kn(i)-1;i&=~(1<<r),n+=1;var s=32-Kn(e)+r;if(30<s){var a=r-r%5;s=(i&(1<<a)-1).toString(32),i>>=a,r-=a,Ti=1<<32-Kn(e)+r|n<<r|i,bi=s+t}else Ti=1<<s|n<<r|i,bi=t}function Df(t){t.return!==null&&(Er(t,1),mg(t,1,0))}function If(t){for(;t===Nl;)Nl=ys[--Ss],ys[Ss]=null,Pl=ys[--Ss],ys[Ss]=null;for(;t===Or;)Or=Pn[--Ln],Pn[Ln]=null,bi=Pn[--Ln],Pn[Ln]=null,Ti=Pn[--Ln],Pn[Ln]=null}var Mn=null,Sn=null,yt=!1,Xn=null;function gg(t,e){var n=Un(5,null,null,0);n.elementType="DELETED",n.stateNode=e,n.return=t,e=t.deletions,e===null?(t.deletions=[n],t.flags|=16):e.push(n)}function vp(t,e){switch(t.tag){case 5:var n=t.type;return e=e.nodeType!==1||n.toLowerCase()!==e.nodeName.toLowerCase()?null:e,e!==null?(t.stateNode=e,Mn=t,Sn=or(e.firstChild),!0):!1;case 6:return e=t.pendingProps===""||e.nodeType!==3?null:e,e!==null?(t.stateNode=e,Mn=t,Sn=null,!0):!1;case 13:return e=e.nodeType!==8?null:e,e!==null?(n=Or!==null?{id:Ti,overflow:bi}:null,t.memoizedState={dehydrated:e,treeContext:n,retryLane:1073741824},n=Un(18,null,null,0),n.stateNode=e,n.return=t,t.child=n,Mn=t,Sn=null,!0):!1;default:return!1}}function Ju(t){return(t.mode&1)!==0&&(t.flags&128)===0}function ed(t){if(yt){var e=Sn;if(e){var n=e;if(!vp(t,e)){if(Ju(t))throw Error(le(418));e=or(n.nextSibling);var i=Mn;e&&vp(t,e)?gg(i,n):(t.flags=t.flags&-4097|2,yt=!1,Mn=t)}}else{if(Ju(t))throw Error(le(418));t.flags=t.flags&-4097|2,yt=!1,Mn=t}}}function _p(t){for(t=t.return;t!==null&&t.tag!==5&&t.tag!==3&&t.tag!==13;)t=t.return;Mn=t}function Mo(t){if(t!==Mn)return!1;if(!yt)return _p(t),yt=!0,!1;var e;if((e=t.tag!==3)&&!(e=t.tag!==5)&&(e=t.type,e=e!=="head"&&e!=="body"&&!Yu(t.type,t.memoizedProps)),e&&(e=Sn)){if(Ju(t))throw xg(),Error(le(418));for(;e;)gg(t,e),e=or(e.nextSibling)}if(_p(t),t.tag===13){if(t=t.memoizedState,t=t!==null?t.dehydrated:null,!t)throw Error(le(317));e:{for(t=t.nextSibling,e=0;t;){if(t.nodeType===8){var n=t.data;if(n==="/$"){if(e===0){Sn=or(t.nextSibling);break e}e--}else n!=="$"&&n!=="$!"&&n!=="$?"||e++}t=t.nextSibling}Sn=null}}else Sn=Mn?or(t.stateNode.nextSibling):null;return!0}function xg(){for(var t=Sn;t;)t=or(t.nextSibling)}function ks(){Sn=Mn=null,yt=!1}function Uf(t){Xn===null?Xn=[t]:Xn.push(t)}var py=Oi.ReactCurrentBatchConfig;function sa(t,e,n){if(t=n.ref,t!==null&&typeof t!="function"&&typeof t!="object"){if(n._owner){if(n=n._owner,n){if(n.tag!==1)throw Error(le(309));var i=n.stateNode}if(!i)throw Error(le(147,t));var r=i,s=""+t;return e!==null&&e.ref!==null&&typeof e.ref=="function"&&e.ref._stringRef===s?e.ref:(e=function(a){var o=r.refs;a===null?delete o[s]:o[s]=a},e._stringRef=s,e)}if(typeof t!="string")throw Error(le(284));if(!n._owner)throw Error(le(290,t))}return t}function wo(t,e){throw t=Object.prototype.toString.call(e),Error(le(31,t==="[object Object]"?"object with keys {"+Object.keys(e).join(", ")+"}":t))}function yp(t){var e=t._init;return e(t._payload)}function vg(t){function e(d,v){if(t){var w=d.deletions;w===null?(d.deletions=[v],d.flags|=16):w.push(v)}}function n(d,v){if(!t)return null;for(;v!==null;)e(d,v),v=v.sibling;return null}function i(d,v){for(d=new Map;v!==null;)v.key!==null?d.set(v.key,v):d.set(v.index,v),v=v.sibling;return d}function r(d,v){return d=dr(d,v),d.index=0,d.sibling=null,d}function s(d,v,w){return d.index=w,t?(w=d.alternate,w!==null?(w=w.index,w<v?(d.flags|=2,v):w):(d.flags|=2,v)):(d.flags|=1048576,v)}function a(d){return t&&d.alternate===null&&(d.flags|=2),d}function o(d,v,w,M){return v===null||v.tag!==6?(v=jc(w,d.mode,M),v.return=d,v):(v=r(v,w),v.return=d,v)}function c(d,v,w,M){var E=w.type;return E===ps?h(d,v,w.props.children,M,w.key):v!==null&&(v.elementType===E||typeof E=="object"&&E!==null&&E.$$typeof===Yi&&yp(E)===v.type)?(M=r(v,w.props),M.ref=sa(d,v,w),M.return=d,M):(M=dl(w.type,w.key,w.props,null,d.mode,M),M.ref=sa(d,v,w),M.return=d,M)}function l(d,v,w,M){return v===null||v.tag!==4||v.stateNode.containerInfo!==w.containerInfo||v.stateNode.implementation!==w.implementation?(v=Xc(w,d.mode,M),v.return=d,v):(v=r(v,w.children||[]),v.return=d,v)}function h(d,v,w,M,E){return v===null||v.tag!==7?(v=Fr(w,d.mode,M,E),v.return=d,v):(v=r(v,w),v.return=d,v)}function f(d,v,w){if(typeof v=="string"&&v!==""||typeof v=="number")return v=jc(""+v,d.mode,w),v.return=d,v;if(typeof v=="object"&&v!==null){switch(v.$$typeof){case fo:return w=dl(v.type,v.key,v.props,null,d.mode,w),w.ref=sa(d,null,v),w.return=d,w;case hs:return v=Xc(v,d.mode,w),v.return=d,v;case Yi:var M=v._init;return f(d,M(v._payload),w)}if(ga(v)||ea(v))return v=Fr(v,d.mode,w,null),v.return=d,v;wo(d,v)}return null}function u(d,v,w,M){var E=v!==null?v.key:null;if(typeof w=="string"&&w!==""||typeof w=="number")return E!==null?null:o(d,v,""+w,M);if(typeof w=="object"&&w!==null){switch(w.$$typeof){case fo:return w.key===E?c(d,v,w,M):null;case hs:return w.key===E?l(d,v,w,M):null;case Yi:return E=w._init,u(d,v,E(w._payload),M)}if(ga(w)||ea(w))return E!==null?null:h(d,v,w,M,null);wo(d,w)}return null}function p(d,v,w,M,E){if(typeof M=="string"&&M!==""||typeof M=="number")return d=d.get(w)||null,o(v,d,""+M,E);if(typeof M=="object"&&M!==null){switch(M.$$typeof){case fo:return d=d.get(M.key===null?w:M.key)||null,c(v,d,M,E);case hs:return d=d.get(M.key===null?w:M.key)||null,l(v,d,M,E);case Yi:var T=M._init;return p(d,v,w,T(M._payload),E)}if(ga(M)||ea(M))return d=d.get(w)||null,h(v,d,M,E,null);wo(v,M)}return null}function m(d,v,w,M){for(var E=null,T=null,C=v,_=v=0,R=null;C!==null&&_<w.length;_++){C.index>_?(R=C,C=null):R=C.sibling;var P=u(d,C,w[_],M);if(P===null){C===null&&(C=R);break}t&&C&&P.alternate===null&&e(d,C),v=s(P,v,_),T===null?E=P:T.sibling=P,T=P,C=R}if(_===w.length)return n(d,C),yt&&Er(d,_),E;if(C===null){for(;_<w.length;_++)C=f(d,w[_],M),C!==null&&(v=s(C,v,_),T===null?E=C:T.sibling=C,T=C);return yt&&Er(d,_),E}for(C=i(d,C);_<w.length;_++)R=p(C,d,_,w[_],M),R!==null&&(t&&R.alternate!==null&&C.delete(R.key===null?_:R.key),v=s(R,v,_),T===null?E=R:T.sibling=R,T=R);return t&&C.forEach(function(A){return e(d,A)}),yt&&Er(d,_),E}function y(d,v,w,M){var E=ea(w);if(typeof E!="function")throw Error(le(150));if(w=E.call(w),w==null)throw Error(le(151));for(var T=E=null,C=v,_=v=0,R=null,P=w.next();C!==null&&!P.done;_++,P=w.next()){C.index>_?(R=C,C=null):R=C.sibling;var A=u(d,C,P.value,M);if(A===null){C===null&&(C=R);break}t&&C&&A.alternate===null&&e(d,C),v=s(A,v,_),T===null?E=A:T.sibling=A,T=A,C=R}if(P.done)return n(d,C),yt&&Er(d,_),E;if(C===null){for(;!P.done;_++,P=w.next())P=f(d,P.value,M),P!==null&&(v=s(P,v,_),T===null?E=P:T.sibling=P,T=P);return yt&&Er(d,_),E}for(C=i(d,C);!P.done;_++,P=w.next())P=p(C,d,_,P.value,M),P!==null&&(t&&P.alternate!==null&&C.delete(P.key===null?_:P.key),v=s(P,v,_),T===null?E=P:T.sibling=P,T=P);return t&&C.forEach(function(L){return e(d,L)}),yt&&Er(d,_),E}function x(d,v,w,M){if(typeof w=="object"&&w!==null&&w.type===ps&&w.key===null&&(w=w.props.children),typeof w=="object"&&w!==null){switch(w.$$typeof){case fo:e:{for(var E=w.key,T=v;T!==null;){if(T.key===E){if(E=w.type,E===ps){if(T.tag===7){n(d,T.sibling),v=r(T,w.props.children),v.return=d,d=v;break e}}else if(T.elementType===E||typeof E=="object"&&E!==null&&E.$$typeof===Yi&&yp(E)===T.type){n(d,T.sibling),v=r(T,w.props),v.ref=sa(d,T,w),v.return=d,d=v;break e}n(d,T);break}else e(d,T);T=T.sibling}w.type===ps?(v=Fr(w.props.children,d.mode,M,w.key),v.return=d,d=v):(M=dl(w.type,w.key,w.props,null,d.mode,M),M.ref=sa(d,v,w),M.return=d,d=M)}return a(d);case hs:e:{for(T=w.key;v!==null;){if(v.key===T)if(v.tag===4&&v.stateNode.containerInfo===w.containerInfo&&v.stateNode.implementation===w.implementation){n(d,v.sibling),v=r(v,w.children||[]),v.return=d,d=v;break e}else{n(d,v);break}else e(d,v);v=v.sibling}v=Xc(w,d.mode,M),v.return=d,d=v}return a(d);case Yi:return T=w._init,x(d,v,T(w._payload),M)}if(ga(w))return m(d,v,w,M);if(ea(w))return y(d,v,w,M);wo(d,w)}return typeof w=="string"&&w!==""||typeof w=="number"?(w=""+w,v!==null&&v.tag===6?(n(d,v.sibling),v=r(v,w),v.return=d,d=v):(n(d,v),v=jc(w,d.mode,M),v.return=d,d=v),a(d)):n(d,v)}return x}var Os=vg(!0),_g=vg(!1),Ll=xr(null),Dl=null,Ms=null,Ff=null;function kf(){Ff=Ms=Dl=null}function Of(t){var e=Ll.current;_t(Ll),t._currentValue=e}function td(t,e,n){for(;t!==null;){var i=t.alternate;if((t.childLanes&e)!==e?(t.childLanes|=e,i!==null&&(i.childLanes|=e)):i!==null&&(i.childLanes&e)!==e&&(i.childLanes|=e),t===n)break;t=t.return}}function Ns(t,e){Dl=t,Ff=Ms=null,t=t.dependencies,t!==null&&t.firstContext!==null&&(t.lanes&e&&(dn=!0),t.firstContext=null)}function On(t){var e=t._currentValue;if(Ff!==t)if(t={context:t,memoizedValue:e,next:null},Ms===null){if(Dl===null)throw Error(le(308));Ms=t,Dl.dependencies={lanes:0,firstContext:t}}else Ms=Ms.next=t;return e}var Pr=null;function Bf(t){Pr===null?Pr=[t]:Pr.push(t)}function yg(t,e,n,i){var r=e.interleaved;return r===null?(n.next=n,Bf(e)):(n.next=r.next,r.next=n),e.interleaved=n,Di(t,i)}function Di(t,e){t.lanes|=e;var n=t.alternate;for(n!==null&&(n.lanes|=e),n=t,t=t.return;t!==null;)t.childLanes|=e,n=t.alternate,n!==null&&(n.childLanes|=e),n=t,t=t.return;return n.tag===3?n.stateNode:null}var Ki=!1;function zf(t){t.updateQueue={baseState:t.memoizedState,firstBaseUpdate:null,lastBaseUpdate:null,shared:{pending:null,interleaved:null,lanes:0},effects:null}}function Sg(t,e){t=t.updateQueue,e.updateQueue===t&&(e.updateQueue={baseState:t.baseState,firstBaseUpdate:t.firstBaseUpdate,lastBaseUpdate:t.lastBaseUpdate,shared:t.shared,effects:t.effects})}function Ci(t,e){return{eventTime:t,lane:e,tag:0,payload:null,callback:null,next:null}}function lr(t,e,n){var i=t.updateQueue;if(i===null)return null;if(i=i.shared,ct&2){var r=i.pending;return r===null?e.next=e:(e.next=r.next,r.next=e),i.pending=e,Di(t,n)}return r=i.interleaved,r===null?(e.next=e,Bf(i)):(e.next=r.next,r.next=e),i.interleaved=e,Di(t,n)}function sl(t,e,n){if(e=e.updateQueue,e!==null&&(e=e.shared,(n&4194240)!==0)){var i=e.lanes;i&=t.pendingLanes,n|=i,e.lanes=n,Tf(t,n)}}function Sp(t,e){var n=t.updateQueue,i=t.alternate;if(i!==null&&(i=i.updateQueue,n===i)){var r=null,s=null;if(n=n.firstBaseUpdate,n!==null){do{var a={eventTime:n.eventTime,lane:n.lane,tag:n.tag,payload:n.payload,callback:n.callback,next:null};s===null?r=s=a:s=s.next=a,n=n.next}while(n!==null);s===null?r=s=e:s=s.next=e}else r=s=e;n={baseState:i.baseState,firstBaseUpdate:r,lastBaseUpdate:s,shared:i.shared,effects:i.effects},t.updateQueue=n;return}t=n.lastBaseUpdate,t===null?n.firstBaseUpdate=e:t.next=e,n.lastBaseUpdate=e}function Il(t,e,n,i){var r=t.updateQueue;Ki=!1;var s=r.firstBaseUpdate,a=r.lastBaseUpdate,o=r.shared.pending;if(o!==null){r.shared.pending=null;var c=o,l=c.next;c.next=null,a===null?s=l:a.next=l,a=c;var h=t.alternate;h!==null&&(h=h.updateQueue,o=h.lastBaseUpdate,o!==a&&(o===null?h.firstBaseUpdate=l:o.next=l,h.lastBaseUpdate=c))}if(s!==null){var f=r.baseState;a=0,h=l=c=null,o=s;do{var u=o.lane,p=o.eventTime;if((i&u)===u){h!==null&&(h=h.next={eventTime:p,lane:0,tag:o.tag,payload:o.payload,callback:o.callback,next:null});e:{var m=t,y=o;switch(u=e,p=n,y.tag){case 1:if(m=y.payload,typeof m=="function"){f=m.call(p,f,u);break e}f=m;break e;case 3:m.flags=m.flags&-65537|128;case 0:if(m=y.payload,u=typeof m=="function"?m.call(p,f,u):m,u==null)break e;f=wt({},f,u);break e;case 2:Ki=!0}}o.callback!==null&&o.lane!==0&&(t.flags|=64,u=r.effects,u===null?r.effects=[o]:u.push(o))}else p={eventTime:p,lane:u,tag:o.tag,payload:o.payload,callback:o.callback,next:null},h===null?(l=h=p,c=f):h=h.next=p,a|=u;if(o=o.next,o===null){if(o=r.shared.pending,o===null)break;u=o,o=u.next,u.next=null,r.lastBaseUpdate=u,r.shared.pending=null}}while(!0);if(h===null&&(c=f),r.baseState=c,r.firstBaseUpdate=l,r.lastBaseUpdate=h,e=r.shared.interleaved,e!==null){r=e;do a|=r.lane,r=r.next;while(r!==e)}else s===null&&(r.shared.lanes=0);zr|=a,t.lanes=a,t.memoizedState=f}}function Mp(t,e,n){if(t=e.effects,e.effects=null,t!==null)for(e=0;e<t.length;e++){var i=t[e],r=i.callback;if(r!==null){if(i.callback=null,i=n,typeof r!="function")throw Error(le(191,r));r.call(i)}}}var ro={},hi=xr(ro),Wa=xr(ro),ja=xr(ro);function Lr(t){if(t===ro)throw Error(le(174));return t}function Vf(t,e){switch(xt(ja,e),xt(Wa,t),xt(hi,ro),t=e.nodeType,t){case 9:case 11:e=(e=e.documentElement)?e.namespaceURI:Uu(null,"");break;default:t=t===8?e.parentNode:e,e=t.namespaceURI||null,t=t.tagName,e=Uu(e,t)}_t(hi),xt(hi,e)}function Bs(){_t(hi),_t(Wa),_t(ja)}function Mg(t){Lr(ja.current);var e=Lr(hi.current),n=Uu(e,t.type);e!==n&&(xt(Wa,t),xt(hi,n))}function Gf(t){Wa.current===t&&(_t(hi),_t(Wa))}var St=xr(0);function Ul(t){for(var e=t;e!==null;){if(e.tag===13){var n=e.memoizedState;if(n!==null&&(n=n.dehydrated,n===null||n.data==="$?"||n.data==="$!"))return e}else if(e.tag===19&&e.memoizedProps.revealOrder!==void 0){if(e.flags&128)return e}else if(e.child!==null){e.child.return=e,e=e.child;continue}if(e===t)break;for(;e.sibling===null;){if(e.return===null||e.return===t)return null;e=e.return}e.sibling.return=e.return,e=e.sibling}return null}var Bc=[];function Hf(){for(var t=0;t<Bc.length;t++)Bc[t]._workInProgressVersionPrimary=null;Bc.length=0}var al=Oi.ReactCurrentDispatcher,zc=Oi.ReactCurrentBatchConfig,Br=0,Mt=null,Ut=null,zt=null,Fl=!1,ba=!1,Xa=0,my=0;function qt(){throw Error(le(321))}function Wf(t,e){if(e===null)return!1;for(var n=0;n<e.length&&n<t.length;n++)if(!Jn(t[n],e[n]))return!1;return!0}function jf(t,e,n,i,r,s){if(Br=s,Mt=e,e.memoizedState=null,e.updateQueue=null,e.lanes=0,al.current=t===null||t.memoizedState===null?_y:yy,t=n(i,r),ba){s=0;do{if(ba=!1,Xa=0,25<=s)throw Error(le(301));s+=1,zt=Ut=null,e.updateQueue=null,al.current=Sy,t=n(i,r)}while(ba)}if(al.current=kl,e=Ut!==null&&Ut.next!==null,Br=0,zt=Ut=Mt=null,Fl=!1,e)throw Error(le(300));return t}function Xf(){var t=Xa!==0;return Xa=0,t}function ai(){var t={memoizedState:null,baseState:null,baseQueue:null,queue:null,next:null};return zt===null?Mt.memoizedState=zt=t:zt=zt.next=t,zt}function Bn(){if(Ut===null){var t=Mt.alternate;t=t!==null?t.memoizedState:null}else t=Ut.next;var e=zt===null?Mt.memoizedState:zt.next;if(e!==null)zt=e,Ut=t;else{if(t===null)throw Error(le(310));Ut=t,t={memoizedState:Ut.memoizedState,baseState:Ut.baseState,baseQueue:Ut.baseQueue,queue:Ut.queue,next:null},zt===null?Mt.memoizedState=zt=t:zt=zt.next=t}return zt}function $a(t,e){return typeof e=="function"?e(t):e}function Vc(t){var e=Bn(),n=e.queue;if(n===null)throw Error(le(311));n.lastRenderedReducer=t;var i=Ut,r=i.baseQueue,s=n.pending;if(s!==null){if(r!==null){var a=r.next;r.next=s.next,s.next=a}i.baseQueue=r=s,n.pending=null}if(r!==null){s=r.next,i=i.baseState;var o=a=null,c=null,l=s;do{var h=l.lane;if((Br&h)===h)c!==null&&(c=c.next={lane:0,action:l.action,hasEagerState:l.hasEagerState,eagerState:l.eagerState,next:null}),i=l.hasEagerState?l.eagerState:t(i,l.action);else{var f={lane:h,action:l.action,hasEagerState:l.hasEagerState,eagerState:l.eagerState,next:null};c===null?(o=c=f,a=i):c=c.next=f,Mt.lanes|=h,zr|=h}l=l.next}while(l!==null&&l!==s);c===null?a=i:c.next=o,Jn(i,e.memoizedState)||(dn=!0),e.memoizedState=i,e.baseState=a,e.baseQueue=c,n.lastRenderedState=i}if(t=n.interleaved,t!==null){r=t;do s=r.lane,Mt.lanes|=s,zr|=s,r=r.next;while(r!==t)}else r===null&&(n.lanes=0);return[e.memoizedState,n.dispatch]}function Gc(t){var e=Bn(),n=e.queue;if(n===null)throw Error(le(311));n.lastRenderedReducer=t;var i=n.dispatch,r=n.pending,s=e.memoizedState;if(r!==null){n.pending=null;var a=r=r.next;do s=t(s,a.action),a=a.next;while(a!==r);Jn(s,e.memoizedState)||(dn=!0),e.memoizedState=s,e.baseQueue===null&&(e.baseState=s),n.lastRenderedState=s}return[s,i]}function wg(){}function Eg(t,e){var n=Mt,i=Bn(),r=e(),s=!Jn(i.memoizedState,r);if(s&&(i.memoizedState=r,dn=!0),i=i.queue,$f(Ag.bind(null,n,i,t),[t]),i.getSnapshot!==e||s||zt!==null&&zt.memoizedState.tag&1){if(n.flags|=2048,qa(9,bg.bind(null,n,i,r,e),void 0,null),Vt===null)throw Error(le(349));Br&30||Tg(n,e,r)}return r}function Tg(t,e,n){t.flags|=16384,t={getSnapshot:e,value:n},e=Mt.updateQueue,e===null?(e={lastEffect:null,stores:null},Mt.updateQueue=e,e.stores=[t]):(n=e.stores,n===null?e.stores=[t]:n.push(t))}function bg(t,e,n,i){e.value=n,e.getSnapshot=i,Cg(e)&&Rg(t)}function Ag(t,e,n){return n(function(){Cg(e)&&Rg(t)})}function Cg(t){var e=t.getSnapshot;t=t.value;try{var n=e();return!Jn(t,n)}catch{return!0}}function Rg(t){var e=Di(t,1);e!==null&&Zn(e,t,1,-1)}function wp(t){var e=ai();return typeof t=="function"&&(t=t()),e.memoizedState=e.baseState=t,t={pending:null,interleaved:null,lanes:0,dispatch:null,lastRenderedReducer:$a,lastRenderedState:t},e.queue=t,t=t.dispatch=vy.bind(null,Mt,t),[e.memoizedState,t]}function qa(t,e,n,i){return t={tag:t,create:e,destroy:n,deps:i,next:null},e=Mt.updateQueue,e===null?(e={lastEffect:null,stores:null},Mt.updateQueue=e,e.lastEffect=t.next=t):(n=e.lastEffect,n===null?e.lastEffect=t.next=t:(i=n.next,n.next=t,t.next=i,e.lastEffect=t)),t}function Ng(){return Bn().memoizedState}function ol(t,e,n,i){var r=ai();Mt.flags|=t,r.memoizedState=qa(1|e,n,void 0,i===void 0?null:i)}function sc(t,e,n,i){var r=Bn();i=i===void 0?null:i;var s=void 0;if(Ut!==null){var a=Ut.memoizedState;if(s=a.destroy,i!==null&&Wf(i,a.deps)){r.memoizedState=qa(e,n,s,i);return}}Mt.flags|=t,r.memoizedState=qa(1|e,n,s,i)}function Ep(t,e){return ol(8390656,8,t,e)}function $f(t,e){return sc(2048,8,t,e)}function Pg(t,e){return sc(4,2,t,e)}function Lg(t,e){return sc(4,4,t,e)}function Dg(t,e){if(typeof e=="function")return t=t(),e(t),function(){e(null)};if(e!=null)return t=t(),e.current=t,function(){e.current=null}}function Ig(t,e,n){return n=n!=null?n.concat([t]):null,sc(4,4,Dg.bind(null,e,t),n)}function qf(){}function Ug(t,e){var n=Bn();e=e===void 0?null:e;var i=n.memoizedState;return i!==null&&e!==null&&Wf(e,i[1])?i[0]:(n.memoizedState=[t,e],t)}function Fg(t,e){var n=Bn();e=e===void 0?null:e;var i=n.memoizedState;return i!==null&&e!==null&&Wf(e,i[1])?i[0]:(t=t(),n.memoizedState=[t,e],t)}function kg(t,e,n){return Br&21?(Jn(n,e)||(n=G0(),Mt.lanes|=n,zr|=n,t.baseState=!0),e):(t.baseState&&(t.baseState=!1,dn=!0),t.memoizedState=n)}function gy(t,e){var n=dt;dt=n!==0&&4>n?n:4,t(!0);var i=zc.transition;zc.transition={};try{t(!1),e()}finally{dt=n,zc.transition=i}}function Og(){return Bn().memoizedState}function xy(t,e,n){var i=ur(t);if(n={lane:i,action:n,hasEagerState:!1,eagerState:null,next:null},Bg(t))zg(e,n);else if(n=yg(t,e,n,i),n!==null){var r=sn();Zn(n,t,i,r),Vg(n,e,i)}}function vy(t,e,n){var i=ur(t),r={lane:i,action:n,hasEagerState:!1,eagerState:null,next:null};if(Bg(t))zg(e,r);else{var s=t.alternate;if(t.lanes===0&&(s===null||s.lanes===0)&&(s=e.lastRenderedReducer,s!==null))try{var a=e.lastRenderedState,o=s(a,n);if(r.hasEagerState=!0,r.eagerState=o,Jn(o,a)){var c=e.interleaved;c===null?(r.next=r,Bf(e)):(r.next=c.next,c.next=r),e.interleaved=r;return}}catch{}finally{}n=yg(t,e,r,i),n!==null&&(r=sn(),Zn(n,t,i,r),Vg(n,e,i))}}function Bg(t){var e=t.alternate;return t===Mt||e!==null&&e===Mt}function zg(t,e){ba=Fl=!0;var n=t.pending;n===null?e.next=e:(e.next=n.next,n.next=e),t.pending=e}function Vg(t,e,n){if(n&4194240){var i=e.lanes;i&=t.pendingLanes,n|=i,e.lanes=n,Tf(t,n)}}var kl={readContext:On,useCallback:qt,useContext:qt,useEffect:qt,useImperativeHandle:qt,useInsertionEffect:qt,useLayoutEffect:qt,useMemo:qt,useReducer:qt,useRef:qt,useState:qt,useDebugValue:qt,useDeferredValue:qt,useTransition:qt,useMutableSource:qt,useSyncExternalStore:qt,useId:qt,unstable_isNewReconciler:!1},_y={readContext:On,useCallback:function(t,e){return ai().memoizedState=[t,e===void 0?null:e],t},useContext:On,useEffect:Ep,useImperativeHandle:function(t,e,n){return n=n!=null?n.concat([t]):null,ol(4194308,4,Dg.bind(null,e,t),n)},useLayoutEffect:function(t,e){return ol(4194308,4,t,e)},useInsertionEffect:function(t,e){return ol(4,2,t,e)},useMemo:function(t,e){var n=ai();return e=e===void 0?null:e,t=t(),n.memoizedState=[t,e],t},useReducer:function(t,e,n){var i=ai();return e=n!==void 0?n(e):e,i.memoizedState=i.baseState=e,t={pending:null,interleaved:null,lanes:0,dispatch:null,lastRenderedReducer:t,lastRenderedState:e},i.queue=t,t=t.dispatch=xy.bind(null,Mt,t),[i.memoizedState,t]},useRef:function(t){var e=ai();return t={current:t},e.memoizedState=t},useState:wp,useDebugValue:qf,useDeferredValue:function(t){return ai().memoizedState=t},useTransition:function(){var t=wp(!1),e=t[0];return t=gy.bind(null,t[1]),ai().memoizedState=t,[e,t]},useMutableSource:function(){},useSyncExternalStore:function(t,e,n){var i=Mt,r=ai();if(yt){if(n===void 0)throw Error(le(407));n=n()}else{if(n=e(),Vt===null)throw Error(le(349));Br&30||Tg(i,e,n)}r.memoizedState=n;var s={value:n,getSnapshot:e};return r.queue=s,Ep(Ag.bind(null,i,s,t),[t]),i.flags|=2048,qa(9,bg.bind(null,i,s,n,e),void 0,null),n},useId:function(){var t=ai(),e=Vt.identifierPrefix;if(yt){var n=bi,i=Ti;n=(i&~(1<<32-Kn(i)-1)).toString(32)+n,e=":"+e+"R"+n,n=Xa++,0<n&&(e+="H"+n.toString(32)),e+=":"}else n=my++,e=":"+e+"r"+n.toString(32)+":";return t.memoizedState=e},unstable_isNewReconciler:!1},yy={readContext:On,useCallback:Ug,useContext:On,useEffect:$f,useImperativeHandle:Ig,useInsertionEffect:Pg,useLayoutEffect:Lg,useMemo:Fg,useReducer:Vc,useRef:Ng,useState:function(){return Vc($a)},useDebugValue:qf,useDeferredValue:function(t){var e=Bn();return kg(e,Ut.memoizedState,t)},useTransition:function(){var t=Vc($a)[0],e=Bn().memoizedState;return[t,e]},useMutableSource:wg,useSyncExternalStore:Eg,useId:Og,unstable_isNewReconciler:!1},Sy={readContext:On,useCallback:Ug,useContext:On,useEffect:$f,useImperativeHandle:Ig,useInsertionEffect:Pg,useLayoutEffect:Lg,useMemo:Fg,useReducer:Gc,useRef:Ng,useState:function(){return Gc($a)},useDebugValue:qf,useDeferredValue:function(t){var e=Bn();return Ut===null?e.memoizedState=t:kg(e,Ut.memoizedState,t)},useTransition:function(){var t=Gc($a)[0],e=Bn().memoizedState;return[t,e]},useMutableSource:wg,useSyncExternalStore:Eg,useId:Og,unstable_isNewReconciler:!1};function Wn(t,e){if(t&&t.defaultProps){e=wt({},e),t=t.defaultProps;for(var n in t)e[n]===void 0&&(e[n]=t[n]);return e}return e}function nd(t,e,n,i){e=t.memoizedState,n=n(i,e),n=n==null?e:wt({},e,n),t.memoizedState=n,t.lanes===0&&(t.updateQueue.baseState=n)}var ac={isMounted:function(t){return(t=t._reactInternals)?$r(t)===t:!1},enqueueSetState:function(t,e,n){t=t._reactInternals;var i=sn(),r=ur(t),s=Ci(i,r);s.payload=e,n!=null&&(s.callback=n),e=lr(t,s,r),e!==null&&(Zn(e,t,r,i),sl(e,t,r))},enqueueReplaceState:function(t,e,n){t=t._reactInternals;var i=sn(),r=ur(t),s=Ci(i,r);s.tag=1,s.payload=e,n!=null&&(s.callback=n),e=lr(t,s,r),e!==null&&(Zn(e,t,r,i),sl(e,t,r))},enqueueForceUpdate:function(t,e){t=t._reactInternals;var n=sn(),i=ur(t),r=Ci(n,i);r.tag=2,e!=null&&(r.callback=e),e=lr(t,r,i),e!==null&&(Zn(e,t,i,n),sl(e,t,i))}};function Tp(t,e,n,i,r,s,a){return t=t.stateNode,typeof t.shouldComponentUpdate=="function"?t.shouldComponentUpdate(i,s,a):e.prototype&&e.prototype.isPureReactComponent?!za(n,i)||!za(r,s):!0}function Gg(t,e,n){var i=!1,r=hr,s=e.contextType;return typeof s=="object"&&s!==null?s=On(s):(r=hn(e)?kr:en.current,i=e.contextTypes,s=(i=i!=null)?Fs(t,r):hr),e=new e(n,s),t.memoizedState=e.state!==null&&e.state!==void 0?e.state:null,e.updater=ac,t.stateNode=e,e._reactInternals=t,i&&(t=t.stateNode,t.__reactInternalMemoizedUnmaskedChildContext=r,t.__reactInternalMemoizedMaskedChildContext=s),e}function bp(t,e,n,i){t=e.state,typeof e.componentWillReceiveProps=="function"&&e.componentWillReceiveProps(n,i),typeof e.UNSAFE_componentWillReceiveProps=="function"&&e.UNSAFE_componentWillReceiveProps(n,i),e.state!==t&&ac.enqueueReplaceState(e,e.state,null)}function id(t,e,n,i){var r=t.stateNode;r.props=n,r.state=t.memoizedState,r.refs={},zf(t);var s=e.contextType;typeof s=="object"&&s!==null?r.context=On(s):(s=hn(e)?kr:en.current,r.context=Fs(t,s)),r.state=t.memoizedState,s=e.getDerivedStateFromProps,typeof s=="function"&&(nd(t,e,s,n),r.state=t.memoizedState),typeof e.getDerivedStateFromProps=="function"||typeof r.getSnapshotBeforeUpdate=="function"||typeof r.UNSAFE_componentWillMount!="function"&&typeof r.componentWillMount!="function"||(e=r.state,typeof r.componentWillMount=="function"&&r.componentWillMount(),typeof r.UNSAFE_componentWillMount=="function"&&r.UNSAFE_componentWillMount(),e!==r.state&&ac.enqueueReplaceState(r,r.state,null),Il(t,n,r,i),r.state=t.memoizedState),typeof r.componentDidMount=="function"&&(t.flags|=4194308)}function zs(t,e){try{var n="",i=e;do n+=Yv(i),i=i.return;while(i);var r=n}catch(s){r=`
Error generating stack: `+s.message+`
`+s.stack}return{value:t,source:e,stack:r,digest:null}}function Hc(t,e,n){return{value:t,source:null,stack:n??null,digest:e??null}}function rd(t,e){try{console.error(e.value)}catch(n){setTimeout(function(){throw n})}}var My=typeof WeakMap=="function"?WeakMap:Map;function Hg(t,e,n){n=Ci(-1,n),n.tag=3,n.payload={element:null};var i=e.value;return n.callback=function(){Bl||(Bl=!0,pd=i),rd(t,e)},n}function Wg(t,e,n){n=Ci(-1,n),n.tag=3;var i=t.type.getDerivedStateFromError;if(typeof i=="function"){var r=e.value;n.payload=function(){return i(r)},n.callback=function(){rd(t,e)}}var s=t.stateNode;return s!==null&&typeof s.componentDidCatch=="function"&&(n.callback=function(){rd(t,e),typeof i!="function"&&(cr===null?cr=new Set([this]):cr.add(this));var a=e.stack;this.componentDidCatch(e.value,{componentStack:a!==null?a:""})}),n}function Ap(t,e,n){var i=t.pingCache;if(i===null){i=t.pingCache=new My;var r=new Set;i.set(e,r)}else r=i.get(e),r===void 0&&(r=new Set,i.set(e,r));r.has(n)||(r.add(n),t=Fy.bind(null,t,e,n),e.then(t,t))}function Cp(t){do{var e;if((e=t.tag===13)&&(e=t.memoizedState,e=e!==null?e.dehydrated!==null:!0),e)return t;t=t.return}while(t!==null);return null}function Rp(t,e,n,i,r){return t.mode&1?(t.flags|=65536,t.lanes=r,t):(t===e?t.flags|=65536:(t.flags|=128,n.flags|=131072,n.flags&=-52805,n.tag===1&&(n.alternate===null?n.tag=17:(e=Ci(-1,1),e.tag=2,lr(n,e,1))),n.lanes|=1),t)}var wy=Oi.ReactCurrentOwner,dn=!1;function rn(t,e,n,i){e.child=t===null?_g(e,null,n,i):Os(e,t.child,n,i)}function Np(t,e,n,i,r){n=n.render;var s=e.ref;return Ns(e,r),i=jf(t,e,n,i,s,r),n=Xf(),t!==null&&!dn?(e.updateQueue=t.updateQueue,e.flags&=-2053,t.lanes&=~r,Ii(t,e,r)):(yt&&n&&Df(e),e.flags|=1,rn(t,e,i,r),e.child)}function Pp(t,e,n,i,r){if(t===null){var s=n.type;return typeof s=="function"&&!nh(s)&&s.defaultProps===void 0&&n.compare===null&&n.defaultProps===void 0?(e.tag=15,e.type=s,jg(t,e,s,i,r)):(t=dl(n.type,null,i,e,e.mode,r),t.ref=e.ref,t.return=e,e.child=t)}if(s=t.child,!(t.lanes&r)){var a=s.memoizedProps;if(n=n.compare,n=n!==null?n:za,n(a,i)&&t.ref===e.ref)return Ii(t,e,r)}return e.flags|=1,t=dr(s,i),t.ref=e.ref,t.return=e,e.child=t}function jg(t,e,n,i,r){if(t!==null){var s=t.memoizedProps;if(za(s,i)&&t.ref===e.ref)if(dn=!1,e.pendingProps=i=s,(t.lanes&r)!==0)t.flags&131072&&(dn=!0);else return e.lanes=t.lanes,Ii(t,e,r)}return sd(t,e,n,i,r)}function Xg(t,e,n){var i=e.pendingProps,r=i.children,s=t!==null?t.memoizedState:null;if(i.mode==="hidden")if(!(e.mode&1))e.memoizedState={baseLanes:0,cachePool:null,transitions:null},xt(Es,yn),yn|=n;else{if(!(n&1073741824))return t=s!==null?s.baseLanes|n:n,e.lanes=e.childLanes=1073741824,e.memoizedState={baseLanes:t,cachePool:null,transitions:null},e.updateQueue=null,xt(Es,yn),yn|=t,null;e.memoizedState={baseLanes:0,cachePool:null,transitions:null},i=s!==null?s.baseLanes:n,xt(Es,yn),yn|=i}else s!==null?(i=s.baseLanes|n,e.memoizedState=null):i=n,xt(Es,yn),yn|=i;return rn(t,e,r,n),e.child}function $g(t,e){var n=e.ref;(t===null&&n!==null||t!==null&&t.ref!==n)&&(e.flags|=512,e.flags|=2097152)}function sd(t,e,n,i,r){var s=hn(n)?kr:en.current;return s=Fs(e,s),Ns(e,r),n=jf(t,e,n,i,s,r),i=Xf(),t!==null&&!dn?(e.updateQueue=t.updateQueue,e.flags&=-2053,t.lanes&=~r,Ii(t,e,r)):(yt&&i&&Df(e),e.flags|=1,rn(t,e,n,r),e.child)}function Lp(t,e,n,i,r){if(hn(n)){var s=!0;Rl(e)}else s=!1;if(Ns(e,r),e.stateNode===null)ll(t,e),Gg(e,n,i),id(e,n,i,r),i=!0;else if(t===null){var a=e.stateNode,o=e.memoizedProps;a.props=o;var c=a.context,l=n.contextType;typeof l=="object"&&l!==null?l=On(l):(l=hn(n)?kr:en.current,l=Fs(e,l));var h=n.getDerivedStateFromProps,f=typeof h=="function"||typeof a.getSnapshotBeforeUpdate=="function";f||typeof a.UNSAFE_componentWillReceiveProps!="function"&&typeof a.componentWillReceiveProps!="function"||(o!==i||c!==l)&&bp(e,a,i,l),Ki=!1;var u=e.memoizedState;a.state=u,Il(e,i,a,r),c=e.memoizedState,o!==i||u!==c||fn.current||Ki?(typeof h=="function"&&(nd(e,n,h,i),c=e.memoizedState),(o=Ki||Tp(e,n,o,i,u,c,l))?(f||typeof a.UNSAFE_componentWillMount!="function"&&typeof a.componentWillMount!="function"||(typeof a.componentWillMount=="function"&&a.componentWillMount(),typeof a.UNSAFE_componentWillMount=="function"&&a.UNSAFE_componentWillMount()),typeof a.componentDidMount=="function"&&(e.flags|=4194308)):(typeof a.componentDidMount=="function"&&(e.flags|=4194308),e.memoizedProps=i,e.memoizedState=c),a.props=i,a.state=c,a.context=l,i=o):(typeof a.componentDidMount=="function"&&(e.flags|=4194308),i=!1)}else{a=e.stateNode,Sg(t,e),o=e.memoizedProps,l=e.type===e.elementType?o:Wn(e.type,o),a.props=l,f=e.pendingProps,u=a.context,c=n.contextType,typeof c=="object"&&c!==null?c=On(c):(c=hn(n)?kr:en.current,c=Fs(e,c));var p=n.getDerivedStateFromProps;(h=typeof p=="function"||typeof a.getSnapshotBeforeUpdate=="function")||typeof a.UNSAFE_componentWillReceiveProps!="function"&&typeof a.componentWillReceiveProps!="function"||(o!==f||u!==c)&&bp(e,a,i,c),Ki=!1,u=e.memoizedState,a.state=u,Il(e,i,a,r);var m=e.memoizedState;o!==f||u!==m||fn.current||Ki?(typeof p=="function"&&(nd(e,n,p,i),m=e.memoizedState),(l=Ki||Tp(e,n,l,i,u,m,c)||!1)?(h||typeof a.UNSAFE_componentWillUpdate!="function"&&typeof a.componentWillUpdate!="function"||(typeof a.componentWillUpdate=="function"&&a.componentWillUpdate(i,m,c),typeof a.UNSAFE_componentWillUpdate=="function"&&a.UNSAFE_componentWillUpdate(i,m,c)),typeof a.componentDidUpdate=="function"&&(e.flags|=4),typeof a.getSnapshotBeforeUpdate=="function"&&(e.flags|=1024)):(typeof a.componentDidUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=4),typeof a.getSnapshotBeforeUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=1024),e.memoizedProps=i,e.memoizedState=m),a.props=i,a.state=m,a.context=c,i=l):(typeof a.componentDidUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=4),typeof a.getSnapshotBeforeUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=1024),i=!1)}return ad(t,e,n,i,s,r)}function ad(t,e,n,i,r,s){$g(t,e);var a=(e.flags&128)!==0;if(!i&&!a)return r&&xp(e,n,!1),Ii(t,e,s);i=e.stateNode,wy.current=e;var o=a&&typeof n.getDerivedStateFromError!="function"?null:i.render();return e.flags|=1,t!==null&&a?(e.child=Os(e,t.child,null,s),e.child=Os(e,null,o,s)):rn(t,e,o,s),e.memoizedState=i.state,r&&xp(e,n,!0),e.child}function qg(t){var e=t.stateNode;e.pendingContext?gp(t,e.pendingContext,e.pendingContext!==e.context):e.context&&gp(t,e.context,!1),Vf(t,e.containerInfo)}function Dp(t,e,n,i,r){return ks(),Uf(r),e.flags|=256,rn(t,e,n,i),e.child}var od={dehydrated:null,treeContext:null,retryLane:0};function ld(t){return{baseLanes:t,cachePool:null,transitions:null}}function Yg(t,e,n){var i=e.pendingProps,r=St.current,s=!1,a=(e.flags&128)!==0,o;if((o=a)||(o=t!==null&&t.memoizedState===null?!1:(r&2)!==0),o?(s=!0,e.flags&=-129):(t===null||t.memoizedState!==null)&&(r|=1),xt(St,r&1),t===null)return ed(e),t=e.memoizedState,t!==null&&(t=t.dehydrated,t!==null)?(e.mode&1?t.data==="$!"?e.lanes=8:e.lanes=1073741824:e.lanes=1,null):(a=i.children,t=i.fallback,s?(i=e.mode,s=e.child,a={mode:"hidden",children:a},!(i&1)&&s!==null?(s.childLanes=0,s.pendingProps=a):s=cc(a,i,0,null),t=Fr(t,i,n,null),s.return=e,t.return=e,s.sibling=t,e.child=s,e.child.memoizedState=ld(n),e.memoizedState=od,t):Yf(e,a));if(r=t.memoizedState,r!==null&&(o=r.dehydrated,o!==null))return Ey(t,e,a,i,o,r,n);if(s){s=i.fallback,a=e.mode,r=t.child,o=r.sibling;var c={mode:"hidden",children:i.children};return!(a&1)&&e.child!==r?(i=e.child,i.childLanes=0,i.pendingProps=c,e.deletions=null):(i=dr(r,c),i.subtreeFlags=r.subtreeFlags&14680064),o!==null?s=dr(o,s):(s=Fr(s,a,n,null),s.flags|=2),s.return=e,i.return=e,i.sibling=s,e.child=i,i=s,s=e.child,a=t.child.memoizedState,a=a===null?ld(n):{baseLanes:a.baseLanes|n,cachePool:null,transitions:a.transitions},s.memoizedState=a,s.childLanes=t.childLanes&~n,e.memoizedState=od,i}return s=t.child,t=s.sibling,i=dr(s,{mode:"visible",children:i.children}),!(e.mode&1)&&(i.lanes=n),i.return=e,i.sibling=null,t!==null&&(n=e.deletions,n===null?(e.deletions=[t],e.flags|=16):n.push(t)),e.child=i,e.memoizedState=null,i}function Yf(t,e){return e=cc({mode:"visible",children:e},t.mode,0,null),e.return=t,t.child=e}function Eo(t,e,n,i){return i!==null&&Uf(i),Os(e,t.child,null,n),t=Yf(e,e.pendingProps.children),t.flags|=2,e.memoizedState=null,t}function Ey(t,e,n,i,r,s,a){if(n)return e.flags&256?(e.flags&=-257,i=Hc(Error(le(422))),Eo(t,e,a,i)):e.memoizedState!==null?(e.child=t.child,e.flags|=128,null):(s=i.fallback,r=e.mode,i=cc({mode:"visible",children:i.children},r,0,null),s=Fr(s,r,a,null),s.flags|=2,i.return=e,s.return=e,i.sibling=s,e.child=i,e.mode&1&&Os(e,t.child,null,a),e.child.memoizedState=ld(a),e.memoizedState=od,s);if(!(e.mode&1))return Eo(t,e,a,null);if(r.data==="$!"){if(i=r.nextSibling&&r.nextSibling.dataset,i)var o=i.dgst;return i=o,s=Error(le(419)),i=Hc(s,i,void 0),Eo(t,e,a,i)}if(o=(a&t.childLanes)!==0,dn||o){if(i=Vt,i!==null){switch(a&-a){case 4:r=2;break;case 16:r=8;break;case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:r=32;break;case 536870912:r=268435456;break;default:r=0}r=r&(i.suspendedLanes|a)?0:r,r!==0&&r!==s.retryLane&&(s.retryLane=r,Di(t,r),Zn(i,t,r,-1))}return th(),i=Hc(Error(le(421))),Eo(t,e,a,i)}return r.data==="$?"?(e.flags|=128,e.child=t.child,e=ky.bind(null,t),r._reactRetry=e,null):(t=s.treeContext,Sn=or(r.nextSibling),Mn=e,yt=!0,Xn=null,t!==null&&(Pn[Ln++]=Ti,Pn[Ln++]=bi,Pn[Ln++]=Or,Ti=t.id,bi=t.overflow,Or=e),e=Yf(e,i.children),e.flags|=4096,e)}function Ip(t,e,n){t.lanes|=e;var i=t.alternate;i!==null&&(i.lanes|=e),td(t.return,e,n)}function Wc(t,e,n,i,r){var s=t.memoizedState;s===null?t.memoizedState={isBackwards:e,rendering:null,renderingStartTime:0,last:i,tail:n,tailMode:r}:(s.isBackwards=e,s.rendering=null,s.renderingStartTime=0,s.last=i,s.tail=n,s.tailMode=r)}function Kg(t,e,n){var i=e.pendingProps,r=i.revealOrder,s=i.tail;if(rn(t,e,i.children,n),i=St.current,i&2)i=i&1|2,e.flags|=128;else{if(t!==null&&t.flags&128)e:for(t=e.child;t!==null;){if(t.tag===13)t.memoizedState!==null&&Ip(t,n,e);else if(t.tag===19)Ip(t,n,e);else if(t.child!==null){t.child.return=t,t=t.child;continue}if(t===e)break e;for(;t.sibling===null;){if(t.return===null||t.return===e)break e;t=t.return}t.sibling.return=t.return,t=t.sibling}i&=1}if(xt(St,i),!(e.mode&1))e.memoizedState=null;else switch(r){case"forwards":for(n=e.child,r=null;n!==null;)t=n.alternate,t!==null&&Ul(t)===null&&(r=n),n=n.sibling;n=r,n===null?(r=e.child,e.child=null):(r=n.sibling,n.sibling=null),Wc(e,!1,r,n,s);break;case"backwards":for(n=null,r=e.child,e.child=null;r!==null;){if(t=r.alternate,t!==null&&Ul(t)===null){e.child=r;break}t=r.sibling,r.sibling=n,n=r,r=t}Wc(e,!0,n,null,s);break;case"together":Wc(e,!1,null,null,void 0);break;default:e.memoizedState=null}return e.child}function ll(t,e){!(e.mode&1)&&t!==null&&(t.alternate=null,e.alternate=null,e.flags|=2)}function Ii(t,e,n){if(t!==null&&(e.dependencies=t.dependencies),zr|=e.lanes,!(n&e.childLanes))return null;if(t!==null&&e.child!==t.child)throw Error(le(153));if(e.child!==null){for(t=e.child,n=dr(t,t.pendingProps),e.child=n,n.return=e;t.sibling!==null;)t=t.sibling,n=n.sibling=dr(t,t.pendingProps),n.return=e;n.sibling=null}return e.child}function Ty(t,e,n){switch(e.tag){case 3:qg(e),ks();break;case 5:Mg(e);break;case 1:hn(e.type)&&Rl(e);break;case 4:Vf(e,e.stateNode.containerInfo);break;case 10:var i=e.type._context,r=e.memoizedProps.value;xt(Ll,i._currentValue),i._currentValue=r;break;case 13:if(i=e.memoizedState,i!==null)return i.dehydrated!==null?(xt(St,St.current&1),e.flags|=128,null):n&e.child.childLanes?Yg(t,e,n):(xt(St,St.current&1),t=Ii(t,e,n),t!==null?t.sibling:null);xt(St,St.current&1);break;case 19:if(i=(n&e.childLanes)!==0,t.flags&128){if(i)return Kg(t,e,n);e.flags|=128}if(r=e.memoizedState,r!==null&&(r.rendering=null,r.tail=null,r.lastEffect=null),xt(St,St.current),i)break;return null;case 22:case 23:return e.lanes=0,Xg(t,e,n)}return Ii(t,e,n)}var Zg,cd,Qg,Jg;Zg=function(t,e){for(var n=e.child;n!==null;){if(n.tag===5||n.tag===6)t.appendChild(n.stateNode);else if(n.tag!==4&&n.child!==null){n.child.return=n,n=n.child;continue}if(n===e)break;for(;n.sibling===null;){if(n.return===null||n.return===e)return;n=n.return}n.sibling.return=n.return,n=n.sibling}};cd=function(){};Qg=function(t,e,n,i){var r=t.memoizedProps;if(r!==i){t=e.stateNode,Lr(hi.current);var s=null;switch(n){case"input":r=Pu(t,r),i=Pu(t,i),s=[];break;case"select":r=wt({},r,{value:void 0}),i=wt({},i,{value:void 0}),s=[];break;case"textarea":r=Iu(t,r),i=Iu(t,i),s=[];break;default:typeof r.onClick!="function"&&typeof i.onClick=="function"&&(t.onclick=Al)}Fu(n,i);var a;n=null;for(l in r)if(!i.hasOwnProperty(l)&&r.hasOwnProperty(l)&&r[l]!=null)if(l==="style"){var o=r[l];for(a in o)o.hasOwnProperty(a)&&(n||(n={}),n[a]="")}else l!=="dangerouslySetInnerHTML"&&l!=="children"&&l!=="suppressContentEditableWarning"&&l!=="suppressHydrationWarning"&&l!=="autoFocus"&&(Da.hasOwnProperty(l)?s||(s=[]):(s=s||[]).push(l,null));for(l in i){var c=i[l];if(o=r!=null?r[l]:void 0,i.hasOwnProperty(l)&&c!==o&&(c!=null||o!=null))if(l==="style")if(o){for(a in o)!o.hasOwnProperty(a)||c&&c.hasOwnProperty(a)||(n||(n={}),n[a]="");for(a in c)c.hasOwnProperty(a)&&o[a]!==c[a]&&(n||(n={}),n[a]=c[a])}else n||(s||(s=[]),s.push(l,n)),n=c;else l==="dangerouslySetInnerHTML"?(c=c?c.__html:void 0,o=o?o.__html:void 0,c!=null&&o!==c&&(s=s||[]).push(l,c)):l==="children"?typeof c!="string"&&typeof c!="number"||(s=s||[]).push(l,""+c):l!=="suppressContentEditableWarning"&&l!=="suppressHydrationWarning"&&(Da.hasOwnProperty(l)?(c!=null&&l==="onScroll"&&vt("scroll",t),s||o===c||(s=[])):(s=s||[]).push(l,c))}n&&(s=s||[]).push("style",n);var l=s;(e.updateQueue=l)&&(e.flags|=4)}};Jg=function(t,e,n,i){n!==i&&(e.flags|=4)};function aa(t,e){if(!yt)switch(t.tailMode){case"hidden":e=t.tail;for(var n=null;e!==null;)e.alternate!==null&&(n=e),e=e.sibling;n===null?t.tail=null:n.sibling=null;break;case"collapsed":n=t.tail;for(var i=null;n!==null;)n.alternate!==null&&(i=n),n=n.sibling;i===null?e||t.tail===null?t.tail=null:t.tail.sibling=null:i.sibling=null}}function Yt(t){var e=t.alternate!==null&&t.alternate.child===t.child,n=0,i=0;if(e)for(var r=t.child;r!==null;)n|=r.lanes|r.childLanes,i|=r.subtreeFlags&14680064,i|=r.flags&14680064,r.return=t,r=r.sibling;else for(r=t.child;r!==null;)n|=r.lanes|r.childLanes,i|=r.subtreeFlags,i|=r.flags,r.return=t,r=r.sibling;return t.subtreeFlags|=i,t.childLanes=n,e}function by(t,e,n){var i=e.pendingProps;switch(If(e),e.tag){case 2:case 16:case 15:case 0:case 11:case 7:case 8:case 12:case 9:case 14:return Yt(e),null;case 1:return hn(e.type)&&Cl(),Yt(e),null;case 3:return i=e.stateNode,Bs(),_t(fn),_t(en),Hf(),i.pendingContext&&(i.context=i.pendingContext,i.pendingContext=null),(t===null||t.child===null)&&(Mo(e)?e.flags|=4:t===null||t.memoizedState.isDehydrated&&!(e.flags&256)||(e.flags|=1024,Xn!==null&&(xd(Xn),Xn=null))),cd(t,e),Yt(e),null;case 5:Gf(e);var r=Lr(ja.current);if(n=e.type,t!==null&&e.stateNode!=null)Qg(t,e,n,i,r),t.ref!==e.ref&&(e.flags|=512,e.flags|=2097152);else{if(!i){if(e.stateNode===null)throw Error(le(166));return Yt(e),null}if(t=Lr(hi.current),Mo(e)){i=e.stateNode,n=e.type;var s=e.memoizedProps;switch(i[li]=e,i[Ha]=s,t=(e.mode&1)!==0,n){case"dialog":vt("cancel",i),vt("close",i);break;case"iframe":case"object":case"embed":vt("load",i);break;case"video":case"audio":for(r=0;r<va.length;r++)vt(va[r],i);break;case"source":vt("error",i);break;case"img":case"image":case"link":vt("error",i),vt("load",i);break;case"details":vt("toggle",i);break;case"input":Hh(i,s),vt("invalid",i);break;case"select":i._wrapperState={wasMultiple:!!s.multiple},vt("invalid",i);break;case"textarea":jh(i,s),vt("invalid",i)}Fu(n,s),r=null;for(var a in s)if(s.hasOwnProperty(a)){var o=s[a];a==="children"?typeof o=="string"?i.textContent!==o&&(s.suppressHydrationWarning!==!0&&So(i.textContent,o,t),r=["children",o]):typeof o=="number"&&i.textContent!==""+o&&(s.suppressHydrationWarning!==!0&&So(i.textContent,o,t),r=["children",""+o]):Da.hasOwnProperty(a)&&o!=null&&a==="onScroll"&&vt("scroll",i)}switch(n){case"input":ho(i),Wh(i,s,!0);break;case"textarea":ho(i),Xh(i);break;case"select":case"option":break;default:typeof s.onClick=="function"&&(i.onclick=Al)}i=r,e.updateQueue=i,i!==null&&(e.flags|=4)}else{a=r.nodeType===9?r:r.ownerDocument,t==="http://www.w3.org/1999/xhtml"&&(t=A0(n)),t==="http://www.w3.org/1999/xhtml"?n==="script"?(t=a.createElement("div"),t.innerHTML="<script><\/script>",t=t.removeChild(t.firstChild)):typeof i.is=="string"?t=a.createElement(n,{is:i.is}):(t=a.createElement(n),n==="select"&&(a=t,i.multiple?a.multiple=!0:i.size&&(a.size=i.size))):t=a.createElementNS(t,n),t[li]=e,t[Ha]=i,Zg(t,e,!1,!1),e.stateNode=t;e:{switch(a=ku(n,i),n){case"dialog":vt("cancel",t),vt("close",t),r=i;break;case"iframe":case"object":case"embed":vt("load",t),r=i;break;case"video":case"audio":for(r=0;r<va.length;r++)vt(va[r],t);r=i;break;case"source":vt("error",t),r=i;break;case"img":case"image":case"link":vt("error",t),vt("load",t),r=i;break;case"details":vt("toggle",t),r=i;break;case"input":Hh(t,i),r=Pu(t,i),vt("invalid",t);break;case"option":r=i;break;case"select":t._wrapperState={wasMultiple:!!i.multiple},r=wt({},i,{value:void 0}),vt("invalid",t);break;case"textarea":jh(t,i),r=Iu(t,i),vt("invalid",t);break;default:r=i}Fu(n,r),o=r;for(s in o)if(o.hasOwnProperty(s)){var c=o[s];s==="style"?N0(t,c):s==="dangerouslySetInnerHTML"?(c=c?c.__html:void 0,c!=null&&C0(t,c)):s==="children"?typeof c=="string"?(n!=="textarea"||c!=="")&&Ia(t,c):typeof c=="number"&&Ia(t,""+c):s!=="suppressContentEditableWarning"&&s!=="suppressHydrationWarning"&&s!=="autoFocus"&&(Da.hasOwnProperty(s)?c!=null&&s==="onScroll"&&vt("scroll",t):c!=null&&_f(t,s,c,a))}switch(n){case"input":ho(t),Wh(t,i,!1);break;case"textarea":ho(t),Xh(t);break;case"option":i.value!=null&&t.setAttribute("value",""+fr(i.value));break;case"select":t.multiple=!!i.multiple,s=i.value,s!=null?bs(t,!!i.multiple,s,!1):i.defaultValue!=null&&bs(t,!!i.multiple,i.defaultValue,!0);break;default:typeof r.onClick=="function"&&(t.onclick=Al)}switch(n){case"button":case"input":case"select":case"textarea":i=!!i.autoFocus;break e;case"img":i=!0;break e;default:i=!1}}i&&(e.flags|=4)}e.ref!==null&&(e.flags|=512,e.flags|=2097152)}return Yt(e),null;case 6:if(t&&e.stateNode!=null)Jg(t,e,t.memoizedProps,i);else{if(typeof i!="string"&&e.stateNode===null)throw Error(le(166));if(n=Lr(ja.current),Lr(hi.current),Mo(e)){if(i=e.stateNode,n=e.memoizedProps,i[li]=e,(s=i.nodeValue!==n)&&(t=Mn,t!==null))switch(t.tag){case 3:So(i.nodeValue,n,(t.mode&1)!==0);break;case 5:t.memoizedProps.suppressHydrationWarning!==!0&&So(i.nodeValue,n,(t.mode&1)!==0)}s&&(e.flags|=4)}else i=(n.nodeType===9?n:n.ownerDocument).createTextNode(i),i[li]=e,e.stateNode=i}return Yt(e),null;case 13:if(_t(St),i=e.memoizedState,t===null||t.memoizedState!==null&&t.memoizedState.dehydrated!==null){if(yt&&Sn!==null&&e.mode&1&&!(e.flags&128))xg(),ks(),e.flags|=98560,s=!1;else if(s=Mo(e),i!==null&&i.dehydrated!==null){if(t===null){if(!s)throw Error(le(318));if(s=e.memoizedState,s=s!==null?s.dehydrated:null,!s)throw Error(le(317));s[li]=e}else ks(),!(e.flags&128)&&(e.memoizedState=null),e.flags|=4;Yt(e),s=!1}else Xn!==null&&(xd(Xn),Xn=null),s=!0;if(!s)return e.flags&65536?e:null}return e.flags&128?(e.lanes=n,e):(i=i!==null,i!==(t!==null&&t.memoizedState!==null)&&i&&(e.child.flags|=8192,e.mode&1&&(t===null||St.current&1?Ft===0&&(Ft=3):th())),e.updateQueue!==null&&(e.flags|=4),Yt(e),null);case 4:return Bs(),cd(t,e),t===null&&Va(e.stateNode.containerInfo),Yt(e),null;case 10:return Of(e.type._context),Yt(e),null;case 17:return hn(e.type)&&Cl(),Yt(e),null;case 19:if(_t(St),s=e.memoizedState,s===null)return Yt(e),null;if(i=(e.flags&128)!==0,a=s.rendering,a===null)if(i)aa(s,!1);else{if(Ft!==0||t!==null&&t.flags&128)for(t=e.child;t!==null;){if(a=Ul(t),a!==null){for(e.flags|=128,aa(s,!1),i=a.updateQueue,i!==null&&(e.updateQueue=i,e.flags|=4),e.subtreeFlags=0,i=n,n=e.child;n!==null;)s=n,t=i,s.flags&=14680066,a=s.alternate,a===null?(s.childLanes=0,s.lanes=t,s.child=null,s.subtreeFlags=0,s.memoizedProps=null,s.memoizedState=null,s.updateQueue=null,s.dependencies=null,s.stateNode=null):(s.childLanes=a.childLanes,s.lanes=a.lanes,s.child=a.child,s.subtreeFlags=0,s.deletions=null,s.memoizedProps=a.memoizedProps,s.memoizedState=a.memoizedState,s.updateQueue=a.updateQueue,s.type=a.type,t=a.dependencies,s.dependencies=t===null?null:{lanes:t.lanes,firstContext:t.firstContext}),n=n.sibling;return xt(St,St.current&1|2),e.child}t=t.sibling}s.tail!==null&&Pt()>Vs&&(e.flags|=128,i=!0,aa(s,!1),e.lanes=4194304)}else{if(!i)if(t=Ul(a),t!==null){if(e.flags|=128,i=!0,n=t.updateQueue,n!==null&&(e.updateQueue=n,e.flags|=4),aa(s,!0),s.tail===null&&s.tailMode==="hidden"&&!a.alternate&&!yt)return Yt(e),null}else 2*Pt()-s.renderingStartTime>Vs&&n!==1073741824&&(e.flags|=128,i=!0,aa(s,!1),e.lanes=4194304);s.isBackwards?(a.sibling=e.child,e.child=a):(n=s.last,n!==null?n.sibling=a:e.child=a,s.last=a)}return s.tail!==null?(e=s.tail,s.rendering=e,s.tail=e.sibling,s.renderingStartTime=Pt(),e.sibling=null,n=St.current,xt(St,i?n&1|2:n&1),e):(Yt(e),null);case 22:case 23:return eh(),i=e.memoizedState!==null,t!==null&&t.memoizedState!==null!==i&&(e.flags|=8192),i&&e.mode&1?yn&1073741824&&(Yt(e),e.subtreeFlags&6&&(e.flags|=8192)):Yt(e),null;case 24:return null;case 25:return null}throw Error(le(156,e.tag))}function Ay(t,e){switch(If(e),e.tag){case 1:return hn(e.type)&&Cl(),t=e.flags,t&65536?(e.flags=t&-65537|128,e):null;case 3:return Bs(),_t(fn),_t(en),Hf(),t=e.flags,t&65536&&!(t&128)?(e.flags=t&-65537|128,e):null;case 5:return Gf(e),null;case 13:if(_t(St),t=e.memoizedState,t!==null&&t.dehydrated!==null){if(e.alternate===null)throw Error(le(340));ks()}return t=e.flags,t&65536?(e.flags=t&-65537|128,e):null;case 19:return _t(St),null;case 4:return Bs(),null;case 10:return Of(e.type._context),null;case 22:case 23:return eh(),null;case 24:return null;default:return null}}var To=!1,Qt=!1,Cy=typeof WeakSet=="function"?WeakSet:Set,Re=null;function ws(t,e){var n=t.ref;if(n!==null)if(typeof n=="function")try{n(null)}catch(i){At(t,e,i)}else n.current=null}function ud(t,e,n){try{n()}catch(i){At(t,e,i)}}var Up=!1;function Ry(t,e){if($u=El,t=rg(),Lf(t)){if("selectionStart"in t)var n={start:t.selectionStart,end:t.selectionEnd};else e:{n=(n=t.ownerDocument)&&n.defaultView||window;var i=n.getSelection&&n.getSelection();if(i&&i.rangeCount!==0){n=i.anchorNode;var r=i.anchorOffset,s=i.focusNode;i=i.focusOffset;try{n.nodeType,s.nodeType}catch{n=null;break e}var a=0,o=-1,c=-1,l=0,h=0,f=t,u=null;t:for(;;){for(var p;f!==n||r!==0&&f.nodeType!==3||(o=a+r),f!==s||i!==0&&f.nodeType!==3||(c=a+i),f.nodeType===3&&(a+=f.nodeValue.length),(p=f.firstChild)!==null;)u=f,f=p;for(;;){if(f===t)break t;if(u===n&&++l===r&&(o=a),u===s&&++h===i&&(c=a),(p=f.nextSibling)!==null)break;f=u,u=f.parentNode}f=p}n=o===-1||c===-1?null:{start:o,end:c}}else n=null}n=n||{start:0,end:0}}else n=null;for(qu={focusedElem:t,selectionRange:n},El=!1,Re=e;Re!==null;)if(e=Re,t=e.child,(e.subtreeFlags&1028)!==0&&t!==null)t.return=e,Re=t;else for(;Re!==null;){e=Re;try{var m=e.alternate;if(e.flags&1024)switch(e.tag){case 0:case 11:case 15:break;case 1:if(m!==null){var y=m.memoizedProps,x=m.memoizedState,d=e.stateNode,v=d.getSnapshotBeforeUpdate(e.elementType===e.type?y:Wn(e.type,y),x);d.__reactInternalSnapshotBeforeUpdate=v}break;case 3:var w=e.stateNode.containerInfo;w.nodeType===1?w.textContent="":w.nodeType===9&&w.documentElement&&w.removeChild(w.documentElement);break;case 5:case 6:case 4:case 17:break;default:throw Error(le(163))}}catch(M){At(e,e.return,M)}if(t=e.sibling,t!==null){t.return=e.return,Re=t;break}Re=e.return}return m=Up,Up=!1,m}function Aa(t,e,n){var i=e.updateQueue;if(i=i!==null?i.lastEffect:null,i!==null){var r=i=i.next;do{if((r.tag&t)===t){var s=r.destroy;r.destroy=void 0,s!==void 0&&ud(e,n,s)}r=r.next}while(r!==i)}}function oc(t,e){if(e=e.updateQueue,e=e!==null?e.lastEffect:null,e!==null){var n=e=e.next;do{if((n.tag&t)===t){var i=n.create;n.destroy=i()}n=n.next}while(n!==e)}}function dd(t){var e=t.ref;if(e!==null){var n=t.stateNode;switch(t.tag){case 5:t=n;break;default:t=n}typeof e=="function"?e(t):e.current=t}}function ex(t){var e=t.alternate;e!==null&&(t.alternate=null,ex(e)),t.child=null,t.deletions=null,t.sibling=null,t.tag===5&&(e=t.stateNode,e!==null&&(delete e[li],delete e[Ha],delete e[Zu],delete e[dy],delete e[fy])),t.stateNode=null,t.return=null,t.dependencies=null,t.memoizedProps=null,t.memoizedState=null,t.pendingProps=null,t.stateNode=null,t.updateQueue=null}function tx(t){return t.tag===5||t.tag===3||t.tag===4}function Fp(t){e:for(;;){for(;t.sibling===null;){if(t.return===null||tx(t.return))return null;t=t.return}for(t.sibling.return=t.return,t=t.sibling;t.tag!==5&&t.tag!==6&&t.tag!==18;){if(t.flags&2||t.child===null||t.tag===4)continue e;t.child.return=t,t=t.child}if(!(t.flags&2))return t.stateNode}}function fd(t,e,n){var i=t.tag;if(i===5||i===6)t=t.stateNode,e?n.nodeType===8?n.parentNode.insertBefore(t,e):n.insertBefore(t,e):(n.nodeType===8?(e=n.parentNode,e.insertBefore(t,n)):(e=n,e.appendChild(t)),n=n._reactRootContainer,n!=null||e.onclick!==null||(e.onclick=Al));else if(i!==4&&(t=t.child,t!==null))for(fd(t,e,n),t=t.sibling;t!==null;)fd(t,e,n),t=t.sibling}function hd(t,e,n){var i=t.tag;if(i===5||i===6)t=t.stateNode,e?n.insertBefore(t,e):n.appendChild(t);else if(i!==4&&(t=t.child,t!==null))for(hd(t,e,n),t=t.sibling;t!==null;)hd(t,e,n),t=t.sibling}var Ht=null,jn=!1;function Gi(t,e,n){for(n=n.child;n!==null;)nx(t,e,n),n=n.sibling}function nx(t,e,n){if(fi&&typeof fi.onCommitFiberUnmount=="function")try{fi.onCommitFiberUnmount(Jl,n)}catch{}switch(n.tag){case 5:Qt||ws(n,e);case 6:var i=Ht,r=jn;Ht=null,Gi(t,e,n),Ht=i,jn=r,Ht!==null&&(jn?(t=Ht,n=n.stateNode,t.nodeType===8?t.parentNode.removeChild(n):t.removeChild(n)):Ht.removeChild(n.stateNode));break;case 18:Ht!==null&&(jn?(t=Ht,n=n.stateNode,t.nodeType===8?kc(t.parentNode,n):t.nodeType===1&&kc(t,n),Oa(t)):kc(Ht,n.stateNode));break;case 4:i=Ht,r=jn,Ht=n.stateNode.containerInfo,jn=!0,Gi(t,e,n),Ht=i,jn=r;break;case 0:case 11:case 14:case 15:if(!Qt&&(i=n.updateQueue,i!==null&&(i=i.lastEffect,i!==null))){r=i=i.next;do{var s=r,a=s.destroy;s=s.tag,a!==void 0&&(s&2||s&4)&&ud(n,e,a),r=r.next}while(r!==i)}Gi(t,e,n);break;case 1:if(!Qt&&(ws(n,e),i=n.stateNode,typeof i.componentWillUnmount=="function"))try{i.props=n.memoizedProps,i.state=n.memoizedState,i.componentWillUnmount()}catch(o){At(n,e,o)}Gi(t,e,n);break;case 21:Gi(t,e,n);break;case 22:n.mode&1?(Qt=(i=Qt)||n.memoizedState!==null,Gi(t,e,n),Qt=i):Gi(t,e,n);break;default:Gi(t,e,n)}}function kp(t){var e=t.updateQueue;if(e!==null){t.updateQueue=null;var n=t.stateNode;n===null&&(n=t.stateNode=new Cy),e.forEach(function(i){var r=Oy.bind(null,t,i);n.has(i)||(n.add(i),i.then(r,r))})}}function zn(t,e){var n=e.deletions;if(n!==null)for(var i=0;i<n.length;i++){var r=n[i];try{var s=t,a=e,o=a;e:for(;o!==null;){switch(o.tag){case 5:Ht=o.stateNode,jn=!1;break e;case 3:Ht=o.stateNode.containerInfo,jn=!0;break e;case 4:Ht=o.stateNode.containerInfo,jn=!0;break e}o=o.return}if(Ht===null)throw Error(le(160));nx(s,a,r),Ht=null,jn=!1;var c=r.alternate;c!==null&&(c.return=null),r.return=null}catch(l){At(r,e,l)}}if(e.subtreeFlags&12854)for(e=e.child;e!==null;)ix(e,t),e=e.sibling}function ix(t,e){var n=t.alternate,i=t.flags;switch(t.tag){case 0:case 11:case 14:case 15:if(zn(e,t),ii(t),i&4){try{Aa(3,t,t.return),oc(3,t)}catch(y){At(t,t.return,y)}try{Aa(5,t,t.return)}catch(y){At(t,t.return,y)}}break;case 1:zn(e,t),ii(t),i&512&&n!==null&&ws(n,n.return);break;case 5:if(zn(e,t),ii(t),i&512&&n!==null&&ws(n,n.return),t.flags&32){var r=t.stateNode;try{Ia(r,"")}catch(y){At(t,t.return,y)}}if(i&4&&(r=t.stateNode,r!=null)){var s=t.memoizedProps,a=n!==null?n.memoizedProps:s,o=t.type,c=t.updateQueue;if(t.updateQueue=null,c!==null)try{o==="input"&&s.type==="radio"&&s.name!=null&&T0(r,s),ku(o,a);var l=ku(o,s);for(a=0;a<c.length;a+=2){var h=c[a],f=c[a+1];h==="style"?N0(r,f):h==="dangerouslySetInnerHTML"?C0(r,f):h==="children"?Ia(r,f):_f(r,h,f,l)}switch(o){case"input":Lu(r,s);break;case"textarea":b0(r,s);break;case"select":var u=r._wrapperState.wasMultiple;r._wrapperState.wasMultiple=!!s.multiple;var p=s.value;p!=null?bs(r,!!s.multiple,p,!1):u!==!!s.multiple&&(s.defaultValue!=null?bs(r,!!s.multiple,s.defaultValue,!0):bs(r,!!s.multiple,s.multiple?[]:"",!1))}r[Ha]=s}catch(y){At(t,t.return,y)}}break;case 6:if(zn(e,t),ii(t),i&4){if(t.stateNode===null)throw Error(le(162));r=t.stateNode,s=t.memoizedProps;try{r.nodeValue=s}catch(y){At(t,t.return,y)}}break;case 3:if(zn(e,t),ii(t),i&4&&n!==null&&n.memoizedState.isDehydrated)try{Oa(e.containerInfo)}catch(y){At(t,t.return,y)}break;case 4:zn(e,t),ii(t);break;case 13:zn(e,t),ii(t),r=t.child,r.flags&8192&&(s=r.memoizedState!==null,r.stateNode.isHidden=s,!s||r.alternate!==null&&r.alternate.memoizedState!==null||(Qf=Pt())),i&4&&kp(t);break;case 22:if(h=n!==null&&n.memoizedState!==null,t.mode&1?(Qt=(l=Qt)||h,zn(e,t),Qt=l):zn(e,t),ii(t),i&8192){if(l=t.memoizedState!==null,(t.stateNode.isHidden=l)&&!h&&t.mode&1)for(Re=t,h=t.child;h!==null;){for(f=Re=h;Re!==null;){switch(u=Re,p=u.child,u.tag){case 0:case 11:case 14:case 15:Aa(4,u,u.return);break;case 1:ws(u,u.return);var m=u.stateNode;if(typeof m.componentWillUnmount=="function"){i=u,n=u.return;try{e=i,m.props=e.memoizedProps,m.state=e.memoizedState,m.componentWillUnmount()}catch(y){At(i,n,y)}}break;case 5:ws(u,u.return);break;case 22:if(u.memoizedState!==null){Bp(f);continue}}p!==null?(p.return=u,Re=p):Bp(f)}h=h.sibling}e:for(h=null,f=t;;){if(f.tag===5){if(h===null){h=f;try{r=f.stateNode,l?(s=r.style,typeof s.setProperty=="function"?s.setProperty("display","none","important"):s.display="none"):(o=f.stateNode,c=f.memoizedProps.style,a=c!=null&&c.hasOwnProperty("display")?c.display:null,o.style.display=R0("display",a))}catch(y){At(t,t.return,y)}}}else if(f.tag===6){if(h===null)try{f.stateNode.nodeValue=l?"":f.memoizedProps}catch(y){At(t,t.return,y)}}else if((f.tag!==22&&f.tag!==23||f.memoizedState===null||f===t)&&f.child!==null){f.child.return=f,f=f.child;continue}if(f===t)break e;for(;f.sibling===null;){if(f.return===null||f.return===t)break e;h===f&&(h=null),f=f.return}h===f&&(h=null),f.sibling.return=f.return,f=f.sibling}}break;case 19:zn(e,t),ii(t),i&4&&kp(t);break;case 21:break;default:zn(e,t),ii(t)}}function ii(t){var e=t.flags;if(e&2){try{e:{for(var n=t.return;n!==null;){if(tx(n)){var i=n;break e}n=n.return}throw Error(le(160))}switch(i.tag){case 5:var r=i.stateNode;i.flags&32&&(Ia(r,""),i.flags&=-33);var s=Fp(t);hd(t,s,r);break;case 3:case 4:var a=i.stateNode.containerInfo,o=Fp(t);fd(t,o,a);break;default:throw Error(le(161))}}catch(c){At(t,t.return,c)}t.flags&=-3}e&4096&&(t.flags&=-4097)}function Ny(t,e,n){Re=t,rx(t)}function rx(t,e,n){for(var i=(t.mode&1)!==0;Re!==null;){var r=Re,s=r.child;if(r.tag===22&&i){var a=r.memoizedState!==null||To;if(!a){var o=r.alternate,c=o!==null&&o.memoizedState!==null||Qt;o=To;var l=Qt;if(To=a,(Qt=c)&&!l)for(Re=r;Re!==null;)a=Re,c=a.child,a.tag===22&&a.memoizedState!==null?zp(r):c!==null?(c.return=a,Re=c):zp(r);for(;s!==null;)Re=s,rx(s),s=s.sibling;Re=r,To=o,Qt=l}Op(t)}else r.subtreeFlags&8772&&s!==null?(s.return=r,Re=s):Op(t)}}function Op(t){for(;Re!==null;){var e=Re;if(e.flags&8772){var n=e.alternate;try{if(e.flags&8772)switch(e.tag){case 0:case 11:case 15:Qt||oc(5,e);break;case 1:var i=e.stateNode;if(e.flags&4&&!Qt)if(n===null)i.componentDidMount();else{var r=e.elementType===e.type?n.memoizedProps:Wn(e.type,n.memoizedProps);i.componentDidUpdate(r,n.memoizedState,i.__reactInternalSnapshotBeforeUpdate)}var s=e.updateQueue;s!==null&&Mp(e,s,i);break;case 3:var a=e.updateQueue;if(a!==null){if(n=null,e.child!==null)switch(e.child.tag){case 5:n=e.child.stateNode;break;case 1:n=e.child.stateNode}Mp(e,a,n)}break;case 5:var o=e.stateNode;if(n===null&&e.flags&4){n=o;var c=e.memoizedProps;switch(e.type){case"button":case"input":case"select":case"textarea":c.autoFocus&&n.focus();break;case"img":c.src&&(n.src=c.src)}}break;case 6:break;case 4:break;case 12:break;case 13:if(e.memoizedState===null){var l=e.alternate;if(l!==null){var h=l.memoizedState;if(h!==null){var f=h.dehydrated;f!==null&&Oa(f)}}}break;case 19:case 17:case 21:case 22:case 23:case 25:break;default:throw Error(le(163))}Qt||e.flags&512&&dd(e)}catch(u){At(e,e.return,u)}}if(e===t){Re=null;break}if(n=e.sibling,n!==null){n.return=e.return,Re=n;break}Re=e.return}}function Bp(t){for(;Re!==null;){var e=Re;if(e===t){Re=null;break}var n=e.sibling;if(n!==null){n.return=e.return,Re=n;break}Re=e.return}}function zp(t){for(;Re!==null;){var e=Re;try{switch(e.tag){case 0:case 11:case 15:var n=e.return;try{oc(4,e)}catch(c){At(e,n,c)}break;case 1:var i=e.stateNode;if(typeof i.componentDidMount=="function"){var r=e.return;try{i.componentDidMount()}catch(c){At(e,r,c)}}var s=e.return;try{dd(e)}catch(c){At(e,s,c)}break;case 5:var a=e.return;try{dd(e)}catch(c){At(e,a,c)}}}catch(c){At(e,e.return,c)}if(e===t){Re=null;break}var o=e.sibling;if(o!==null){o.return=e.return,Re=o;break}Re=e.return}}var Py=Math.ceil,Ol=Oi.ReactCurrentDispatcher,Kf=Oi.ReactCurrentOwner,Fn=Oi.ReactCurrentBatchConfig,ct=0,Vt=null,It=null,jt=0,yn=0,Es=xr(0),Ft=0,Ya=null,zr=0,lc=0,Zf=0,Ca=null,un=null,Qf=0,Vs=1/0,wi=null,Bl=!1,pd=null,cr=null,bo=!1,nr=null,zl=0,Ra=0,md=null,cl=-1,ul=0;function sn(){return ct&6?Pt():cl!==-1?cl:cl=Pt()}function ur(t){return t.mode&1?ct&2&&jt!==0?jt&-jt:py.transition!==null?(ul===0&&(ul=G0()),ul):(t=dt,t!==0||(t=window.event,t=t===void 0?16:Y0(t.type)),t):1}function Zn(t,e,n,i){if(50<Ra)throw Ra=0,md=null,Error(le(185));to(t,n,i),(!(ct&2)||t!==Vt)&&(t===Vt&&(!(ct&2)&&(lc|=n),Ft===4&&Ji(t,jt)),pn(t,i),n===1&&ct===0&&!(e.mode&1)&&(Vs=Pt()+500,rc&&vr()))}function pn(t,e){var n=t.callbackNode;p_(t,e);var i=wl(t,t===Vt?jt:0);if(i===0)n!==null&&Yh(n),t.callbackNode=null,t.callbackPriority=0;else if(e=i&-i,t.callbackPriority!==e){if(n!=null&&Yh(n),e===1)t.tag===0?hy(Vp.bind(null,t)):pg(Vp.bind(null,t)),cy(function(){!(ct&6)&&vr()}),n=null;else{switch(H0(i)){case 1:n=Ef;break;case 4:n=z0;break;case 16:n=Ml;break;case 536870912:n=V0;break;default:n=Ml}n=fx(n,sx.bind(null,t))}t.callbackPriority=e,t.callbackNode=n}}function sx(t,e){if(cl=-1,ul=0,ct&6)throw Error(le(327));var n=t.callbackNode;if(Ps()&&t.callbackNode!==n)return null;var i=wl(t,t===Vt?jt:0);if(i===0)return null;if(i&30||i&t.expiredLanes||e)e=Vl(t,i);else{e=i;var r=ct;ct|=2;var s=ox();(Vt!==t||jt!==e)&&(wi=null,Vs=Pt()+500,Ur(t,e));do try{Iy();break}catch(o){ax(t,o)}while(!0);kf(),Ol.current=s,ct=r,It!==null?e=0:(Vt=null,jt=0,e=Ft)}if(e!==0){if(e===2&&(r=Gu(t),r!==0&&(i=r,e=gd(t,r))),e===1)throw n=Ya,Ur(t,0),Ji(t,i),pn(t,Pt()),n;if(e===6)Ji(t,i);else{if(r=t.current.alternate,!(i&30)&&!Ly(r)&&(e=Vl(t,i),e===2&&(s=Gu(t),s!==0&&(i=s,e=gd(t,s))),e===1))throw n=Ya,Ur(t,0),Ji(t,i),pn(t,Pt()),n;switch(t.finishedWork=r,t.finishedLanes=i,e){case 0:case 1:throw Error(le(345));case 2:Tr(t,un,wi);break;case 3:if(Ji(t,i),(i&130023424)===i&&(e=Qf+500-Pt(),10<e)){if(wl(t,0)!==0)break;if(r=t.suspendedLanes,(r&i)!==i){sn(),t.pingedLanes|=t.suspendedLanes&r;break}t.timeoutHandle=Ku(Tr.bind(null,t,un,wi),e);break}Tr(t,un,wi);break;case 4:if(Ji(t,i),(i&4194240)===i)break;for(e=t.eventTimes,r=-1;0<i;){var a=31-Kn(i);s=1<<a,a=e[a],a>r&&(r=a),i&=~s}if(i=r,i=Pt()-i,i=(120>i?120:480>i?480:1080>i?1080:1920>i?1920:3e3>i?3e3:4320>i?4320:1960*Py(i/1960))-i,10<i){t.timeoutHandle=Ku(Tr.bind(null,t,un,wi),i);break}Tr(t,un,wi);break;case 5:Tr(t,un,wi);break;default:throw Error(le(329))}}}return pn(t,Pt()),t.callbackNode===n?sx.bind(null,t):null}function gd(t,e){var n=Ca;return t.current.memoizedState.isDehydrated&&(Ur(t,e).flags|=256),t=Vl(t,e),t!==2&&(e=un,un=n,e!==null&&xd(e)),t}function xd(t){un===null?un=t:un.push.apply(un,t)}function Ly(t){for(var e=t;;){if(e.flags&16384){var n=e.updateQueue;if(n!==null&&(n=n.stores,n!==null))for(var i=0;i<n.length;i++){var r=n[i],s=r.getSnapshot;r=r.value;try{if(!Jn(s(),r))return!1}catch{return!1}}}if(n=e.child,e.subtreeFlags&16384&&n!==null)n.return=e,e=n;else{if(e===t)break;for(;e.sibling===null;){if(e.return===null||e.return===t)return!0;e=e.return}e.sibling.return=e.return,e=e.sibling}}return!0}function Ji(t,e){for(e&=~Zf,e&=~lc,t.suspendedLanes|=e,t.pingedLanes&=~e,t=t.expirationTimes;0<e;){var n=31-Kn(e),i=1<<n;t[n]=-1,e&=~i}}function Vp(t){if(ct&6)throw Error(le(327));Ps();var e=wl(t,0);if(!(e&1))return pn(t,Pt()),null;var n=Vl(t,e);if(t.tag!==0&&n===2){var i=Gu(t);i!==0&&(e=i,n=gd(t,i))}if(n===1)throw n=Ya,Ur(t,0),Ji(t,e),pn(t,Pt()),n;if(n===6)throw Error(le(345));return t.finishedWork=t.current.alternate,t.finishedLanes=e,Tr(t,un,wi),pn(t,Pt()),null}function Jf(t,e){var n=ct;ct|=1;try{return t(e)}finally{ct=n,ct===0&&(Vs=Pt()+500,rc&&vr())}}function Vr(t){nr!==null&&nr.tag===0&&!(ct&6)&&Ps();var e=ct;ct|=1;var n=Fn.transition,i=dt;try{if(Fn.transition=null,dt=1,t)return t()}finally{dt=i,Fn.transition=n,ct=e,!(ct&6)&&vr()}}function eh(){yn=Es.current,_t(Es)}function Ur(t,e){t.finishedWork=null,t.finishedLanes=0;var n=t.timeoutHandle;if(n!==-1&&(t.timeoutHandle=-1,ly(n)),It!==null)for(n=It.return;n!==null;){var i=n;switch(If(i),i.tag){case 1:i=i.type.childContextTypes,i!=null&&Cl();break;case 3:Bs(),_t(fn),_t(en),Hf();break;case 5:Gf(i);break;case 4:Bs();break;case 13:_t(St);break;case 19:_t(St);break;case 10:Of(i.type._context);break;case 22:case 23:eh()}n=n.return}if(Vt=t,It=t=dr(t.current,null),jt=yn=e,Ft=0,Ya=null,Zf=lc=zr=0,un=Ca=null,Pr!==null){for(e=0;e<Pr.length;e++)if(n=Pr[e],i=n.interleaved,i!==null){n.interleaved=null;var r=i.next,s=n.pending;if(s!==null){var a=s.next;s.next=r,i.next=a}n.pending=i}Pr=null}return t}function ax(t,e){do{var n=It;try{if(kf(),al.current=kl,Fl){for(var i=Mt.memoizedState;i!==null;){var r=i.queue;r!==null&&(r.pending=null),i=i.next}Fl=!1}if(Br=0,zt=Ut=Mt=null,ba=!1,Xa=0,Kf.current=null,n===null||n.return===null){Ft=1,Ya=e,It=null;break}e:{var s=t,a=n.return,o=n,c=e;if(e=jt,o.flags|=32768,c!==null&&typeof c=="object"&&typeof c.then=="function"){var l=c,h=o,f=h.tag;if(!(h.mode&1)&&(f===0||f===11||f===15)){var u=h.alternate;u?(h.updateQueue=u.updateQueue,h.memoizedState=u.memoizedState,h.lanes=u.lanes):(h.updateQueue=null,h.memoizedState=null)}var p=Cp(a);if(p!==null){p.flags&=-257,Rp(p,a,o,s,e),p.mode&1&&Ap(s,l,e),e=p,c=l;var m=e.updateQueue;if(m===null){var y=new Set;y.add(c),e.updateQueue=y}else m.add(c);break e}else{if(!(e&1)){Ap(s,l,e),th();break e}c=Error(le(426))}}else if(yt&&o.mode&1){var x=Cp(a);if(x!==null){!(x.flags&65536)&&(x.flags|=256),Rp(x,a,o,s,e),Uf(zs(c,o));break e}}s=c=zs(c,o),Ft!==4&&(Ft=2),Ca===null?Ca=[s]:Ca.push(s),s=a;do{switch(s.tag){case 3:s.flags|=65536,e&=-e,s.lanes|=e;var d=Hg(s,c,e);Sp(s,d);break e;case 1:o=c;var v=s.type,w=s.stateNode;if(!(s.flags&128)&&(typeof v.getDerivedStateFromError=="function"||w!==null&&typeof w.componentDidCatch=="function"&&(cr===null||!cr.has(w)))){s.flags|=65536,e&=-e,s.lanes|=e;var M=Wg(s,o,e);Sp(s,M);break e}}s=s.return}while(s!==null)}cx(n)}catch(E){e=E,It===n&&n!==null&&(It=n=n.return);continue}break}while(!0)}function ox(){var t=Ol.current;return Ol.current=kl,t===null?kl:t}function th(){(Ft===0||Ft===3||Ft===2)&&(Ft=4),Vt===null||!(zr&268435455)&&!(lc&268435455)||Ji(Vt,jt)}function Vl(t,e){var n=ct;ct|=2;var i=ox();(Vt!==t||jt!==e)&&(wi=null,Ur(t,e));do try{Dy();break}catch(r){ax(t,r)}while(!0);if(kf(),ct=n,Ol.current=i,It!==null)throw Error(le(261));return Vt=null,jt=0,Ft}function Dy(){for(;It!==null;)lx(It)}function Iy(){for(;It!==null&&!s_();)lx(It)}function lx(t){var e=dx(t.alternate,t,yn);t.memoizedProps=t.pendingProps,e===null?cx(t):It=e,Kf.current=null}function cx(t){var e=t;do{var n=e.alternate;if(t=e.return,e.flags&32768){if(n=Ay(n,e),n!==null){n.flags&=32767,It=n;return}if(t!==null)t.flags|=32768,t.subtreeFlags=0,t.deletions=null;else{Ft=6,It=null;return}}else if(n=by(n,e,yn),n!==null){It=n;return}if(e=e.sibling,e!==null){It=e;return}It=e=t}while(e!==null);Ft===0&&(Ft=5)}function Tr(t,e,n){var i=dt,r=Fn.transition;try{Fn.transition=null,dt=1,Uy(t,e,n,i)}finally{Fn.transition=r,dt=i}return null}function Uy(t,e,n,i){do Ps();while(nr!==null);if(ct&6)throw Error(le(327));n=t.finishedWork;var r=t.finishedLanes;if(n===null)return null;if(t.finishedWork=null,t.finishedLanes=0,n===t.current)throw Error(le(177));t.callbackNode=null,t.callbackPriority=0;var s=n.lanes|n.childLanes;if(m_(t,s),t===Vt&&(It=Vt=null,jt=0),!(n.subtreeFlags&2064)&&!(n.flags&2064)||bo||(bo=!0,fx(Ml,function(){return Ps(),null})),s=(n.flags&15990)!==0,n.subtreeFlags&15990||s){s=Fn.transition,Fn.transition=null;var a=dt;dt=1;var o=ct;ct|=4,Kf.current=null,Ry(t,n),ix(n,t),ty(qu),El=!!$u,qu=$u=null,t.current=n,Ny(n),a_(),ct=o,dt=a,Fn.transition=s}else t.current=n;if(bo&&(bo=!1,nr=t,zl=r),s=t.pendingLanes,s===0&&(cr=null),c_(n.stateNode),pn(t,Pt()),e!==null)for(i=t.onRecoverableError,n=0;n<e.length;n++)r=e[n],i(r.value,{componentStack:r.stack,digest:r.digest});if(Bl)throw Bl=!1,t=pd,pd=null,t;return zl&1&&t.tag!==0&&Ps(),s=t.pendingLanes,s&1?t===md?Ra++:(Ra=0,md=t):Ra=0,vr(),null}function Ps(){if(nr!==null){var t=H0(zl),e=Fn.transition,n=dt;try{if(Fn.transition=null,dt=16>t?16:t,nr===null)var i=!1;else{if(t=nr,nr=null,zl=0,ct&6)throw Error(le(331));var r=ct;for(ct|=4,Re=t.current;Re!==null;){var s=Re,a=s.child;if(Re.flags&16){var o=s.deletions;if(o!==null){for(var c=0;c<o.length;c++){var l=o[c];for(Re=l;Re!==null;){var h=Re;switch(h.tag){case 0:case 11:case 15:Aa(8,h,s)}var f=h.child;if(f!==null)f.return=h,Re=f;else for(;Re!==null;){h=Re;var u=h.sibling,p=h.return;if(ex(h),h===l){Re=null;break}if(u!==null){u.return=p,Re=u;break}Re=p}}}var m=s.alternate;if(m!==null){var y=m.child;if(y!==null){m.child=null;do{var x=y.sibling;y.sibling=null,y=x}while(y!==null)}}Re=s}}if(s.subtreeFlags&2064&&a!==null)a.return=s,Re=a;else e:for(;Re!==null;){if(s=Re,s.flags&2048)switch(s.tag){case 0:case 11:case 15:Aa(9,s,s.return)}var d=s.sibling;if(d!==null){d.return=s.return,Re=d;break e}Re=s.return}}var v=t.current;for(Re=v;Re!==null;){a=Re;var w=a.child;if(a.subtreeFlags&2064&&w!==null)w.return=a,Re=w;else e:for(a=v;Re!==null;){if(o=Re,o.flags&2048)try{switch(o.tag){case 0:case 11:case 15:oc(9,o)}}catch(E){At(o,o.return,E)}if(o===a){Re=null;break e}var M=o.sibling;if(M!==null){M.return=o.return,Re=M;break e}Re=o.return}}if(ct=r,vr(),fi&&typeof fi.onPostCommitFiberRoot=="function")try{fi.onPostCommitFiberRoot(Jl,t)}catch{}i=!0}return i}finally{dt=n,Fn.transition=e}}return!1}function Gp(t,e,n){e=zs(n,e),e=Hg(t,e,1),t=lr(t,e,1),e=sn(),t!==null&&(to(t,1,e),pn(t,e))}function At(t,e,n){if(t.tag===3)Gp(t,t,n);else for(;e!==null;){if(e.tag===3){Gp(e,t,n);break}else if(e.tag===1){var i=e.stateNode;if(typeof e.type.getDerivedStateFromError=="function"||typeof i.componentDidCatch=="function"&&(cr===null||!cr.has(i))){t=zs(n,t),t=Wg(e,t,1),e=lr(e,t,1),t=sn(),e!==null&&(to(e,1,t),pn(e,t));break}}e=e.return}}function Fy(t,e,n){var i=t.pingCache;i!==null&&i.delete(e),e=sn(),t.pingedLanes|=t.suspendedLanes&n,Vt===t&&(jt&n)===n&&(Ft===4||Ft===3&&(jt&130023424)===jt&&500>Pt()-Qf?Ur(t,0):Zf|=n),pn(t,e)}function ux(t,e){e===0&&(t.mode&1?(e=go,go<<=1,!(go&130023424)&&(go=4194304)):e=1);var n=sn();t=Di(t,e),t!==null&&(to(t,e,n),pn(t,n))}function ky(t){var e=t.memoizedState,n=0;e!==null&&(n=e.retryLane),ux(t,n)}function Oy(t,e){var n=0;switch(t.tag){case 13:var i=t.stateNode,r=t.memoizedState;r!==null&&(n=r.retryLane);break;case 19:i=t.stateNode;break;default:throw Error(le(314))}i!==null&&i.delete(e),ux(t,n)}var dx;dx=function(t,e,n){if(t!==null)if(t.memoizedProps!==e.pendingProps||fn.current)dn=!0;else{if(!(t.lanes&n)&&!(e.flags&128))return dn=!1,Ty(t,e,n);dn=!!(t.flags&131072)}else dn=!1,yt&&e.flags&1048576&&mg(e,Pl,e.index);switch(e.lanes=0,e.tag){case 2:var i=e.type;ll(t,e),t=e.pendingProps;var r=Fs(e,en.current);Ns(e,n),r=jf(null,e,i,t,r,n);var s=Xf();return e.flags|=1,typeof r=="object"&&r!==null&&typeof r.render=="function"&&r.$$typeof===void 0?(e.tag=1,e.memoizedState=null,e.updateQueue=null,hn(i)?(s=!0,Rl(e)):s=!1,e.memoizedState=r.state!==null&&r.state!==void 0?r.state:null,zf(e),r.updater=ac,e.stateNode=r,r._reactInternals=e,id(e,i,t,n),e=ad(null,e,i,!0,s,n)):(e.tag=0,yt&&s&&Df(e),rn(null,e,r,n),e=e.child),e;case 16:i=e.elementType;e:{switch(ll(t,e),t=e.pendingProps,r=i._init,i=r(i._payload),e.type=i,r=e.tag=zy(i),t=Wn(i,t),r){case 0:e=sd(null,e,i,t,n);break e;case 1:e=Lp(null,e,i,t,n);break e;case 11:e=Np(null,e,i,t,n);break e;case 14:e=Pp(null,e,i,Wn(i.type,t),n);break e}throw Error(le(306,i,""))}return e;case 0:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:Wn(i,r),sd(t,e,i,r,n);case 1:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:Wn(i,r),Lp(t,e,i,r,n);case 3:e:{if(qg(e),t===null)throw Error(le(387));i=e.pendingProps,s=e.memoizedState,r=s.element,Sg(t,e),Il(e,i,null,n);var a=e.memoizedState;if(i=a.element,s.isDehydrated)if(s={element:i,isDehydrated:!1,cache:a.cache,pendingSuspenseBoundaries:a.pendingSuspenseBoundaries,transitions:a.transitions},e.updateQueue.baseState=s,e.memoizedState=s,e.flags&256){r=zs(Error(le(423)),e),e=Dp(t,e,i,n,r);break e}else if(i!==r){r=zs(Error(le(424)),e),e=Dp(t,e,i,n,r);break e}else for(Sn=or(e.stateNode.containerInfo.firstChild),Mn=e,yt=!0,Xn=null,n=_g(e,null,i,n),e.child=n;n;)n.flags=n.flags&-3|4096,n=n.sibling;else{if(ks(),i===r){e=Ii(t,e,n);break e}rn(t,e,i,n)}e=e.child}return e;case 5:return Mg(e),t===null&&ed(e),i=e.type,r=e.pendingProps,s=t!==null?t.memoizedProps:null,a=r.children,Yu(i,r)?a=null:s!==null&&Yu(i,s)&&(e.flags|=32),$g(t,e),rn(t,e,a,n),e.child;case 6:return t===null&&ed(e),null;case 13:return Yg(t,e,n);case 4:return Vf(e,e.stateNode.containerInfo),i=e.pendingProps,t===null?e.child=Os(e,null,i,n):rn(t,e,i,n),e.child;case 11:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:Wn(i,r),Np(t,e,i,r,n);case 7:return rn(t,e,e.pendingProps,n),e.child;case 8:return rn(t,e,e.pendingProps.children,n),e.child;case 12:return rn(t,e,e.pendingProps.children,n),e.child;case 10:e:{if(i=e.type._context,r=e.pendingProps,s=e.memoizedProps,a=r.value,xt(Ll,i._currentValue),i._currentValue=a,s!==null)if(Jn(s.value,a)){if(s.children===r.children&&!fn.current){e=Ii(t,e,n);break e}}else for(s=e.child,s!==null&&(s.return=e);s!==null;){var o=s.dependencies;if(o!==null){a=s.child;for(var c=o.firstContext;c!==null;){if(c.context===i){if(s.tag===1){c=Ci(-1,n&-n),c.tag=2;var l=s.updateQueue;if(l!==null){l=l.shared;var h=l.pending;h===null?c.next=c:(c.next=h.next,h.next=c),l.pending=c}}s.lanes|=n,c=s.alternate,c!==null&&(c.lanes|=n),td(s.return,n,e),o.lanes|=n;break}c=c.next}}else if(s.tag===10)a=s.type===e.type?null:s.child;else if(s.tag===18){if(a=s.return,a===null)throw Error(le(341));a.lanes|=n,o=a.alternate,o!==null&&(o.lanes|=n),td(a,n,e),a=s.sibling}else a=s.child;if(a!==null)a.return=s;else for(a=s;a!==null;){if(a===e){a=null;break}if(s=a.sibling,s!==null){s.return=a.return,a=s;break}a=a.return}s=a}rn(t,e,r.children,n),e=e.child}return e;case 9:return r=e.type,i=e.pendingProps.children,Ns(e,n),r=On(r),i=i(r),e.flags|=1,rn(t,e,i,n),e.child;case 14:return i=e.type,r=Wn(i,e.pendingProps),r=Wn(i.type,r),Pp(t,e,i,r,n);case 15:return jg(t,e,e.type,e.pendingProps,n);case 17:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:Wn(i,r),ll(t,e),e.tag=1,hn(i)?(t=!0,Rl(e)):t=!1,Ns(e,n),Gg(e,i,r),id(e,i,r,n),ad(null,e,i,!0,t,n);case 19:return Kg(t,e,n);case 22:return Xg(t,e,n)}throw Error(le(156,e.tag))};function fx(t,e){return B0(t,e)}function By(t,e,n,i){this.tag=t,this.key=n,this.sibling=this.child=this.return=this.stateNode=this.type=this.elementType=null,this.index=0,this.ref=null,this.pendingProps=e,this.dependencies=this.memoizedState=this.updateQueue=this.memoizedProps=null,this.mode=i,this.subtreeFlags=this.flags=0,this.deletions=null,this.childLanes=this.lanes=0,this.alternate=null}function Un(t,e,n,i){return new By(t,e,n,i)}function nh(t){return t=t.prototype,!(!t||!t.isReactComponent)}function zy(t){if(typeof t=="function")return nh(t)?1:0;if(t!=null){if(t=t.$$typeof,t===Sf)return 11;if(t===Mf)return 14}return 2}function dr(t,e){var n=t.alternate;return n===null?(n=Un(t.tag,e,t.key,t.mode),n.elementType=t.elementType,n.type=t.type,n.stateNode=t.stateNode,n.alternate=t,t.alternate=n):(n.pendingProps=e,n.type=t.type,n.flags=0,n.subtreeFlags=0,n.deletions=null),n.flags=t.flags&14680064,n.childLanes=t.childLanes,n.lanes=t.lanes,n.child=t.child,n.memoizedProps=t.memoizedProps,n.memoizedState=t.memoizedState,n.updateQueue=t.updateQueue,e=t.dependencies,n.dependencies=e===null?null:{lanes:e.lanes,firstContext:e.firstContext},n.sibling=t.sibling,n.index=t.index,n.ref=t.ref,n}function dl(t,e,n,i,r,s){var a=2;if(i=t,typeof t=="function")nh(t)&&(a=1);else if(typeof t=="string")a=5;else e:switch(t){case ps:return Fr(n.children,r,s,e);case yf:a=8,r|=8;break;case Au:return t=Un(12,n,e,r|2),t.elementType=Au,t.lanes=s,t;case Cu:return t=Un(13,n,e,r),t.elementType=Cu,t.lanes=s,t;case Ru:return t=Un(19,n,e,r),t.elementType=Ru,t.lanes=s,t;case M0:return cc(n,r,s,e);default:if(typeof t=="object"&&t!==null)switch(t.$$typeof){case y0:a=10;break e;case S0:a=9;break e;case Sf:a=11;break e;case Mf:a=14;break e;case Yi:a=16,i=null;break e}throw Error(le(130,t==null?t:typeof t,""))}return e=Un(a,n,e,r),e.elementType=t,e.type=i,e.lanes=s,e}function Fr(t,e,n,i){return t=Un(7,t,i,e),t.lanes=n,t}function cc(t,e,n,i){return t=Un(22,t,i,e),t.elementType=M0,t.lanes=n,t.stateNode={isHidden:!1},t}function jc(t,e,n){return t=Un(6,t,null,e),t.lanes=n,t}function Xc(t,e,n){return e=Un(4,t.children!==null?t.children:[],t.key,e),e.lanes=n,e.stateNode={containerInfo:t.containerInfo,pendingChildren:null,implementation:t.implementation},e}function Vy(t,e,n,i,r){this.tag=e,this.containerInfo=t,this.finishedWork=this.pingCache=this.current=this.pendingChildren=null,this.timeoutHandle=-1,this.callbackNode=this.pendingContext=this.context=null,this.callbackPriority=0,this.eventTimes=bc(0),this.expirationTimes=bc(-1),this.entangledLanes=this.finishedLanes=this.mutableReadLanes=this.expiredLanes=this.pingedLanes=this.suspendedLanes=this.pendingLanes=0,this.entanglements=bc(0),this.identifierPrefix=i,this.onRecoverableError=r,this.mutableSourceEagerHydrationData=null}function ih(t,e,n,i,r,s,a,o,c){return t=new Vy(t,e,n,o,c),e===1?(e=1,s===!0&&(e|=8)):e=0,s=Un(3,null,null,e),t.current=s,s.stateNode=t,s.memoizedState={element:i,isDehydrated:n,cache:null,transitions:null,pendingSuspenseBoundaries:null},zf(s),t}function Gy(t,e,n){var i=3<arguments.length&&arguments[3]!==void 0?arguments[3]:null;return{$$typeof:hs,key:i==null?null:""+i,children:t,containerInfo:e,implementation:n}}function hx(t){if(!t)return hr;t=t._reactInternals;e:{if($r(t)!==t||t.tag!==1)throw Error(le(170));var e=t;do{switch(e.tag){case 3:e=e.stateNode.context;break e;case 1:if(hn(e.type)){e=e.stateNode.__reactInternalMemoizedMergedChildContext;break e}}e=e.return}while(e!==null);throw Error(le(171))}if(t.tag===1){var n=t.type;if(hn(n))return hg(t,n,e)}return e}function px(t,e,n,i,r,s,a,o,c){return t=ih(n,i,!0,t,r,s,a,o,c),t.context=hx(null),n=t.current,i=sn(),r=ur(n),s=Ci(i,r),s.callback=e??null,lr(n,s,r),t.current.lanes=r,to(t,r,i),pn(t,i),t}function uc(t,e,n,i){var r=e.current,s=sn(),a=ur(r);return n=hx(n),e.context===null?e.context=n:e.pendingContext=n,e=Ci(s,a),e.payload={element:t},i=i===void 0?null:i,i!==null&&(e.callback=i),t=lr(r,e,a),t!==null&&(Zn(t,r,a,s),sl(t,r,a)),a}function Gl(t){if(t=t.current,!t.child)return null;switch(t.child.tag){case 5:return t.child.stateNode;default:return t.child.stateNode}}function Hp(t,e){if(t=t.memoizedState,t!==null&&t.dehydrated!==null){var n=t.retryLane;t.retryLane=n!==0&&n<e?n:e}}function rh(t,e){Hp(t,e),(t=t.alternate)&&Hp(t,e)}function Hy(){return null}var mx=typeof reportError=="function"?reportError:function(t){console.error(t)};function sh(t){this._internalRoot=t}dc.prototype.render=sh.prototype.render=function(t){var e=this._internalRoot;if(e===null)throw Error(le(409));uc(t,e,null,null)};dc.prototype.unmount=sh.prototype.unmount=function(){var t=this._internalRoot;if(t!==null){this._internalRoot=null;var e=t.containerInfo;Vr(function(){uc(null,t,null,null)}),e[Li]=null}};function dc(t){this._internalRoot=t}dc.prototype.unstable_scheduleHydration=function(t){if(t){var e=X0();t={blockedOn:null,target:t,priority:e};for(var n=0;n<Qi.length&&e!==0&&e<Qi[n].priority;n++);Qi.splice(n,0,t),n===0&&q0(t)}};function ah(t){return!(!t||t.nodeType!==1&&t.nodeType!==9&&t.nodeType!==11)}function fc(t){return!(!t||t.nodeType!==1&&t.nodeType!==9&&t.nodeType!==11&&(t.nodeType!==8||t.nodeValue!==" react-mount-point-unstable "))}function Wp(){}function Wy(t,e,n,i,r){if(r){if(typeof i=="function"){var s=i;i=function(){var l=Gl(a);s.call(l)}}var a=px(e,i,t,0,null,!1,!1,"",Wp);return t._reactRootContainer=a,t[Li]=a.current,Va(t.nodeType===8?t.parentNode:t),Vr(),a}for(;r=t.lastChild;)t.removeChild(r);if(typeof i=="function"){var o=i;i=function(){var l=Gl(c);o.call(l)}}var c=ih(t,0,!1,null,null,!1,!1,"",Wp);return t._reactRootContainer=c,t[Li]=c.current,Va(t.nodeType===8?t.parentNode:t),Vr(function(){uc(e,c,n,i)}),c}function hc(t,e,n,i,r){var s=n._reactRootContainer;if(s){var a=s;if(typeof r=="function"){var o=r;r=function(){var c=Gl(a);o.call(c)}}uc(e,a,t,r)}else a=Wy(n,e,t,r,i);return Gl(a)}W0=function(t){switch(t.tag){case 3:var e=t.stateNode;if(e.current.memoizedState.isDehydrated){var n=xa(e.pendingLanes);n!==0&&(Tf(e,n|1),pn(e,Pt()),!(ct&6)&&(Vs=Pt()+500,vr()))}break;case 13:Vr(function(){var i=Di(t,1);if(i!==null){var r=sn();Zn(i,t,1,r)}}),rh(t,1)}};bf=function(t){if(t.tag===13){var e=Di(t,134217728);if(e!==null){var n=sn();Zn(e,t,134217728,n)}rh(t,134217728)}};j0=function(t){if(t.tag===13){var e=ur(t),n=Di(t,e);if(n!==null){var i=sn();Zn(n,t,e,i)}rh(t,e)}};X0=function(){return dt};$0=function(t,e){var n=dt;try{return dt=t,e()}finally{dt=n}};Bu=function(t,e,n){switch(e){case"input":if(Lu(t,n),e=n.name,n.type==="radio"&&e!=null){for(n=t;n.parentNode;)n=n.parentNode;for(n=n.querySelectorAll("input[name="+JSON.stringify(""+e)+'][type="radio"]'),e=0;e<n.length;e++){var i=n[e];if(i!==t&&i.form===t.form){var r=ic(i);if(!r)throw Error(le(90));E0(i),Lu(i,r)}}}break;case"textarea":b0(t,n);break;case"select":e=n.value,e!=null&&bs(t,!!n.multiple,e,!1)}};D0=Jf;I0=Vr;var jy={usingClientEntryPoint:!1,Events:[io,vs,ic,P0,L0,Jf]},oa={findFiberByHostInstance:Nr,bundleType:0,version:"18.3.1",rendererPackageName:"react-dom"},Xy={bundleType:oa.bundleType,version:oa.version,rendererPackageName:oa.rendererPackageName,rendererConfig:oa.rendererConfig,overrideHookState:null,overrideHookStateDeletePath:null,overrideHookStateRenamePath:null,overrideProps:null,overridePropsDeletePath:null,overridePropsRenamePath:null,setErrorHandler:null,setSuspenseHandler:null,scheduleUpdate:null,currentDispatcherRef:Oi.ReactCurrentDispatcher,findHostInstanceByFiber:function(t){return t=k0(t),t===null?null:t.stateNode},findFiberByHostInstance:oa.findFiberByHostInstance||Hy,findHostInstancesForRefresh:null,scheduleRefresh:null,scheduleRoot:null,setRefreshHandler:null,getCurrentFiber:null,reconcilerVersion:"18.3.1-next-f1338f8080-20240426"};if(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__<"u"){var Ao=__REACT_DEVTOOLS_GLOBAL_HOOK__;if(!Ao.isDisabled&&Ao.supportsFiber)try{Jl=Ao.inject(Xy),fi=Ao}catch{}}Tn.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED=jy;Tn.createPortal=function(t,e){var n=2<arguments.length&&arguments[2]!==void 0?arguments[2]:null;if(!ah(e))throw Error(le(200));return Gy(t,e,null,n)};Tn.createRoot=function(t,e){if(!ah(t))throw Error(le(299));var n=!1,i="",r=mx;return e!=null&&(e.unstable_strictMode===!0&&(n=!0),e.identifierPrefix!==void 0&&(i=e.identifierPrefix),e.onRecoverableError!==void 0&&(r=e.onRecoverableError)),e=ih(t,1,!1,null,null,n,!1,i,r),t[Li]=e.current,Va(t.nodeType===8?t.parentNode:t),new sh(e)};Tn.findDOMNode=function(t){if(t==null)return null;if(t.nodeType===1)return t;var e=t._reactInternals;if(e===void 0)throw typeof t.render=="function"?Error(le(188)):(t=Object.keys(t).join(","),Error(le(268,t)));return t=k0(e),t=t===null?null:t.stateNode,t};Tn.flushSync=function(t){return Vr(t)};Tn.hydrate=function(t,e,n){if(!fc(e))throw Error(le(200));return hc(null,t,e,!0,n)};Tn.hydrateRoot=function(t,e,n){if(!ah(t))throw Error(le(405));var i=n!=null&&n.hydratedSources||null,r=!1,s="",a=mx;if(n!=null&&(n.unstable_strictMode===!0&&(r=!0),n.identifierPrefix!==void 0&&(s=n.identifierPrefix),n.onRecoverableError!==void 0&&(a=n.onRecoverableError)),e=px(e,null,t,1,n??null,r,!1,s,a),t[Li]=e.current,Va(t),i)for(t=0;t<i.length;t++)n=i[t],r=n._getVersion,r=r(n._source),e.mutableSourceEagerHydrationData==null?e.mutableSourceEagerHydrationData=[n,r]:e.mutableSourceEagerHydrationData.push(n,r);return new dc(e)};Tn.render=function(t,e,n){if(!fc(e))throw Error(le(200));return hc(null,t,e,!1,n)};Tn.unmountComponentAtNode=function(t){if(!fc(t))throw Error(le(40));return t._reactRootContainer?(Vr(function(){hc(null,null,t,!1,function(){t._reactRootContainer=null,t[Li]=null})}),!0):!1};Tn.unstable_batchedUpdates=Jf;Tn.unstable_renderSubtreeIntoContainer=function(t,e,n,i){if(!fc(n))throw Error(le(200));if(t==null||t._reactInternals===void 0)throw Error(le(38));return hc(t,e,n,!1,i)};Tn.version="18.3.1-next-f1338f8080-20240426";function gx(){if(!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__>"u"||typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE!="function"))try{__REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(gx)}catch(t){console.error(t)}}gx(),g0.exports=Tn;var xx=g0.exports,jp=xx;Tu.createRoot=jp.createRoot,Tu.hydrateRoot=jp.hydrateRoot;/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */const oh="185",$y=0,Xp=1,qy=2,fl=1,Yy=2,_a=3,pr=0,mn=1,ci=2,Ri=0,Ls=1,Ar=2,$p=3,qp=4,Ky=5,Cr=100,Zy=101,Qy=102,Jy=103,eS=104,tS=200,nS=201,iS=202,rS=203,vd=204,_d=205,sS=206,aS=207,oS=208,lS=209,cS=210,uS=211,dS=212,fS=213,hS=214,yd=0,Sd=1,Md=2,Gs=3,wd=4,Ed=5,Td=6,bd=7,vx=0,pS=1,mS=2,pi=0,_x=1,yx=2,Sx=3,Mx=4,wx=5,Ex=6,Tx=7,bx=300,Gr=301,Hs=302,$c=303,qc=304,pc=306,Ad=1e3,Ai=1001,Cd=1002,Wt=1003,gS=1004,Co=1005,Jt=1006,Yc=1007,Dr=1008,In=1009,Ax=1010,Cx=1011,Ka=1012,lh=1013,gi=1014,ui=1015,Ui=1016,ch=1017,uh=1018,Za=1020,Rx=35902,Nx=35899,Px=1021,Lx=1022,qn=1023,Fi=1026,Ir=1027,Dx=1028,dh=1029,Hr=1030,fh=1031,hh=1033,hl=33776,pl=33777,ml=33778,gl=33779,Rd=35840,Nd=35841,Pd=35842,Ld=35843,Dd=36196,Id=37492,Ud=37496,Fd=37488,kd=37489,Hl=37490,Od=37491,Bd=37808,zd=37809,Vd=37810,Gd=37811,Hd=37812,Wd=37813,jd=37814,Xd=37815,$d=37816,qd=37817,Yd=37818,Kd=37819,Zd=37820,Qd=37821,Jd=36492,ef=36494,tf=36495,nf=36283,rf=36284,Wl=36285,sf=36286,xS=3200,Yp=0,vS=1,er="",Nn="srgb",jl="srgb-linear",Xl="linear",ut="srgb",Qr=7680,Kp=519,_S=512,yS=513,SS=514,ph=515,MS=516,wS=517,mh=518,ES=519,Zp=35044,Qp="300 es",di=2e3,$l=2001;function TS(t){for(let e=t.length-1;e>=0;--e)if(t[e]>=65535)return!0;return!1}function ql(t){return document.createElementNS("http://www.w3.org/1999/xhtml",t)}function bS(){const t=ql("canvas");return t.style.display="block",t}const Jp={};function em(...t){const e="THREE."+t.shift();console.log(e,...t)}function Ix(t){const e=t[0];if(typeof e=="string"&&e.startsWith("TSL:")){const n=t[1];n&&n.isStackTrace?t[0]+=" "+n.getLocation():t[1]='Stack trace not available. Enable "THREE.Node.captureStackTrace" to capture stack traces.'}return t}function We(...t){t=Ix(t);const e="THREE."+t.shift();{const n=t[0];n&&n.isStackTrace?console.warn(n.getError(e)):console.warn(e,...t)}}function lt(...t){t=Ix(t);const e="THREE."+t.shift();{const n=t[0];n&&n.isStackTrace?console.error(n.getError(e)):console.error(e,...t)}}function Ds(...t){const e=t.join(" ");e in Jp||(Jp[e]=!0,We(...t))}function AS(t,e,n){return new Promise(function(i,r){function s(){switch(t.clientWaitSync(e,t.SYNC_FLUSH_COMMANDS_BIT,0)){case t.WAIT_FAILED:r();break;case t.TIMEOUT_EXPIRED:setTimeout(s,n);break;default:i()}}setTimeout(s,n)})}const CS={[yd]:Sd,[Md]:Td,[wd]:bd,[Gs]:Ed,[Sd]:yd,[Td]:Md,[bd]:wd,[Ed]:Gs};class qr{addEventListener(e,n){this._listeners===void 0&&(this._listeners={});const i=this._listeners;i[e]===void 0&&(i[e]=[]),i[e].indexOf(n)===-1&&i[e].push(n)}hasEventListener(e,n){const i=this._listeners;return i===void 0?!1:i[e]!==void 0&&i[e].indexOf(n)!==-1}removeEventListener(e,n){const i=this._listeners;if(i===void 0)return;const r=i[e];if(r!==void 0){const s=r.indexOf(n);s!==-1&&r.splice(s,1)}}dispatchEvent(e){const n=this._listeners;if(n===void 0)return;const i=n[e.type];if(i!==void 0){e.target=this;const r=i.slice(0);for(let s=0,a=r.length;s<a;s++)r[s].call(this,e);e.target=null}}}const Kt=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];let tm=1234567;const Na=Math.PI/180,Qa=180/Math.PI;function Zs(){const t=Math.random()*4294967295|0,e=Math.random()*4294967295|0,n=Math.random()*4294967295|0,i=Math.random()*4294967295|0;return(Kt[t&255]+Kt[t>>8&255]+Kt[t>>16&255]+Kt[t>>24&255]+"-"+Kt[e&255]+Kt[e>>8&255]+"-"+Kt[e>>16&15|64]+Kt[e>>24&255]+"-"+Kt[n&63|128]+Kt[n>>8&255]+"-"+Kt[n>>16&255]+Kt[n>>24&255]+Kt[i&255]+Kt[i>>8&255]+Kt[i>>16&255]+Kt[i>>24&255]).toLowerCase()}function it(t,e,n){return Math.max(e,Math.min(n,t))}function gh(t,e){return(t%e+e)%e}function RS(t,e,n,i,r){return i+(t-e)*(r-i)/(n-e)}function NS(t,e,n){return t!==e?(n-t)/(e-t):0}function Pa(t,e,n){return(1-n)*t+n*e}function PS(t,e,n,i){return Pa(t,e,1-Math.exp(-n*i))}function LS(t,e=1){return e-Math.abs(gh(t,e*2)-e)}function DS(t,e,n){return t<=e?0:t>=n?1:(t=(t-e)/(n-e),t*t*(3-2*t))}function IS(t,e,n){return t<=e?0:t>=n?1:(t=(t-e)/(n-e),t*t*t*(t*(t*6-15)+10))}function US(t,e){return t+Math.floor(Math.random()*(e-t+1))}function FS(t,e){return t+Math.random()*(e-t)}function kS(t){return t*(.5-Math.random())}function OS(t){t!==void 0&&(tm=t);let e=tm+=1831565813;return e=Math.imul(e^e>>>15,e|1),e^=e+Math.imul(e^e>>>7,e|61),((e^e>>>14)>>>0)/4294967296}function BS(t){return t*Na}function zS(t){return t*Qa}function VS(t){return(t&t-1)===0&&t!==0}function GS(t){return Math.pow(2,Math.ceil(Math.log(t)/Math.LN2))}function HS(t){return Math.pow(2,Math.floor(Math.log(t)/Math.LN2))}function WS(t,e,n,i,r){const s=Math.cos,a=Math.sin,o=s(n/2),c=a(n/2),l=s((e+i)/2),h=a((e+i)/2),f=s((e-i)/2),u=a((e-i)/2),p=s((i-e)/2),m=a((i-e)/2);switch(r){case"XYX":t.set(o*h,c*f,c*u,o*l);break;case"YZY":t.set(c*u,o*h,c*f,o*l);break;case"ZXZ":t.set(c*f,c*u,o*h,o*l);break;case"XZX":t.set(o*h,c*m,c*p,o*l);break;case"YXY":t.set(c*p,o*h,c*m,o*l);break;case"ZYZ":t.set(c*m,c*p,o*h,o*l);break;default:We("MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+r)}}function fs(t,e){switch(e.constructor){case Float32Array:return t;case Uint32Array:return t/4294967295;case Uint16Array:return t/65535;case Uint8Array:return t/255;case Int32Array:return Math.max(t/2147483647,-1);case Int16Array:return Math.max(t/32767,-1);case Int8Array:return Math.max(t/127,-1);default:throw new Error("THREE.MathUtils: Invalid component type.")}}function tn(t,e){switch(e.constructor){case Float32Array:return t;case Uint32Array:return Math.round(t*4294967295);case Uint16Array:return Math.round(t*65535);case Uint8Array:return Math.round(t*255);case Int32Array:return Math.round(t*2147483647);case Int16Array:return Math.round(t*32767);case Int8Array:return Math.round(t*127);default:throw new Error("THREE.MathUtils: Invalid component type.")}}const Kc={DEG2RAD:Na,RAD2DEG:Qa,generateUUID:Zs,clamp:it,euclideanModulo:gh,mapLinear:RS,inverseLerp:NS,lerp:Pa,damp:PS,pingpong:LS,smoothstep:DS,smootherstep:IS,randInt:US,randFloat:FS,randFloatSpread:kS,seededRandom:OS,degToRad:BS,radToDeg:zS,isPowerOfTwo:VS,ceilPowerOfTwo:GS,floorPowerOfTwo:HS,setQuaternionFromProperEuler:WS,normalize:tn,denormalize:fs},wh=class wh{constructor(e=0,n=0){this.x=e,this.y=n}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,n){return this.x=e,this.y=n,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;default:throw new Error("THREE.Vector2: index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("THREE.Vector2: index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){const n=this.x,i=this.y,r=e.elements;return this.x=r[0]*n+r[3]*i+r[6],this.y=r[1]*n+r[4]*i+r[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,n){return this.x=it(this.x,e.x,n.x),this.y=it(this.y,e.y,n.y),this}clampScalar(e,n){return this.x=it(this.x,e,n),this.y=it(this.y,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(it(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){const n=Math.sqrt(this.lengthSq()*e.lengthSq());if(n===0)return Math.PI/2;const i=this.dot(e)/n;return Math.acos(it(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const n=this.x-e.x,i=this.y-e.y;return n*n+i*i}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this}rotateAround(e,n){const i=Math.cos(n),r=Math.sin(n),s=this.x-e.x,a=this.y-e.y;return this.x=s*i-a*r+e.x,this.y=s*r+a*i+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}};wh.prototype.isVector2=!0;let st=wh;class Qs{constructor(e=0,n=0,i=0,r=1){this.isQuaternion=!0,this._x=e,this._y=n,this._z=i,this._w=r}static slerpFlat(e,n,i,r,s,a,o){let c=i[r+0],l=i[r+1],h=i[r+2],f=i[r+3],u=s[a+0],p=s[a+1],m=s[a+2],y=s[a+3];if(f!==y||c!==u||l!==p||h!==m){let x=c*u+l*p+h*m+f*y;x<0&&(u=-u,p=-p,m=-m,y=-y,x=-x);let d=1-o;if(x<.9995){const v=Math.acos(x),w=Math.sin(v);d=Math.sin(d*v)/w,o=Math.sin(o*v)/w,c=c*d+u*o,l=l*d+p*o,h=h*d+m*o,f=f*d+y*o}else{c=c*d+u*o,l=l*d+p*o,h=h*d+m*o,f=f*d+y*o;const v=1/Math.sqrt(c*c+l*l+h*h+f*f);c*=v,l*=v,h*=v,f*=v}}e[n]=c,e[n+1]=l,e[n+2]=h,e[n+3]=f}static multiplyQuaternionsFlat(e,n,i,r,s,a){const o=i[r],c=i[r+1],l=i[r+2],h=i[r+3],f=s[a],u=s[a+1],p=s[a+2],m=s[a+3];return e[n]=o*m+h*f+c*p-l*u,e[n+1]=c*m+h*u+l*f-o*p,e[n+2]=l*m+h*p+o*u-c*f,e[n+3]=h*m-o*f-c*u-l*p,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,n,i,r){return this._x=e,this._y=n,this._z=i,this._w=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,n=!0){const i=e._x,r=e._y,s=e._z,a=e._order,o=Math.cos,c=Math.sin,l=o(i/2),h=o(r/2),f=o(s/2),u=c(i/2),p=c(r/2),m=c(s/2);switch(a){case"XYZ":this._x=u*h*f+l*p*m,this._y=l*p*f-u*h*m,this._z=l*h*m+u*p*f,this._w=l*h*f-u*p*m;break;case"YXZ":this._x=u*h*f+l*p*m,this._y=l*p*f-u*h*m,this._z=l*h*m-u*p*f,this._w=l*h*f+u*p*m;break;case"ZXY":this._x=u*h*f-l*p*m,this._y=l*p*f+u*h*m,this._z=l*h*m+u*p*f,this._w=l*h*f-u*p*m;break;case"ZYX":this._x=u*h*f-l*p*m,this._y=l*p*f+u*h*m,this._z=l*h*m-u*p*f,this._w=l*h*f+u*p*m;break;case"YZX":this._x=u*h*f+l*p*m,this._y=l*p*f+u*h*m,this._z=l*h*m-u*p*f,this._w=l*h*f-u*p*m;break;case"XZY":this._x=u*h*f-l*p*m,this._y=l*p*f-u*h*m,this._z=l*h*m+u*p*f,this._w=l*h*f+u*p*m;break;default:We("Quaternion: .setFromEuler() encountered an unknown order: "+a)}return n===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,n){const i=n/2,r=Math.sin(i);return this._x=e.x*r,this._y=e.y*r,this._z=e.z*r,this._w=Math.cos(i),this._onChangeCallback(),this}setFromRotationMatrix(e){const n=e.elements,i=n[0],r=n[4],s=n[8],a=n[1],o=n[5],c=n[9],l=n[2],h=n[6],f=n[10],u=i+o+f;if(u>0){const p=.5/Math.sqrt(u+1);this._w=.25/p,this._x=(h-c)*p,this._y=(s-l)*p,this._z=(a-r)*p}else if(i>o&&i>f){const p=2*Math.sqrt(1+i-o-f);this._w=(h-c)/p,this._x=.25*p,this._y=(r+a)/p,this._z=(s+l)/p}else if(o>f){const p=2*Math.sqrt(1+o-i-f);this._w=(s-l)/p,this._x=(r+a)/p,this._y=.25*p,this._z=(c+h)/p}else{const p=2*Math.sqrt(1+f-i-o);this._w=(a-r)/p,this._x=(s+l)/p,this._y=(c+h)/p,this._z=.25*p}return this._onChangeCallback(),this}setFromUnitVectors(e,n){let i=e.dot(n)+1;return i<1e-8?(i=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=i):(this._x=0,this._y=-e.z,this._z=e.y,this._w=i)):(this._x=e.y*n.z-e.z*n.y,this._y=e.z*n.x-e.x*n.z,this._z=e.x*n.y-e.y*n.x,this._w=i),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(it(this.dot(e),-1,1)))}rotateTowards(e,n){const i=this.angleTo(e);if(i===0)return this;const r=Math.min(1,n/i);return this.slerp(e,r),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,n){const i=e._x,r=e._y,s=e._z,a=e._w,o=n._x,c=n._y,l=n._z,h=n._w;return this._x=i*h+a*o+r*l-s*c,this._y=r*h+a*c+s*o-i*l,this._z=s*h+a*l+i*c-r*o,this._w=a*h-i*o-r*c-s*l,this._onChangeCallback(),this}slerp(e,n){let i=e._x,r=e._y,s=e._z,a=e._w,o=this.dot(e);o<0&&(i=-i,r=-r,s=-s,a=-a,o=-o);let c=1-n;if(o<.9995){const l=Math.acos(o),h=Math.sin(l);c=Math.sin(c*l)/h,n=Math.sin(n*l)/h,this._x=this._x*c+i*n,this._y=this._y*c+r*n,this._z=this._z*c+s*n,this._w=this._w*c+a*n,this._onChangeCallback()}else this._x=this._x*c+i*n,this._y=this._y*c+r*n,this._z=this._z*c+s*n,this._w=this._w*c+a*n,this.normalize();return this}slerpQuaternions(e,n,i){return this.copy(e).slerp(n,i)}random(){const e=2*Math.PI*Math.random(),n=2*Math.PI*Math.random(),i=Math.random(),r=Math.sqrt(1-i),s=Math.sqrt(i);return this.set(r*Math.sin(e),r*Math.cos(e),s*Math.sin(n),s*Math.cos(n))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,n=0){return this._x=e[n],this._y=e[n+1],this._z=e[n+2],this._w=e[n+3],this._onChangeCallback(),this}toArray(e=[],n=0){return e[n]=this._x,e[n+1]=this._y,e[n+2]=this._z,e[n+3]=this._w,e}fromBufferAttribute(e,n){return this._x=e.getX(n),this._y=e.getY(n),this._z=e.getZ(n),this._w=e.getW(n),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}const Eh=class Eh{constructor(e=0,n=0,i=0){this.x=e,this.y=n,this.z=i}set(e,n,i){return i===void 0&&(i=this.z),this.x=e,this.y=n,this.z=i,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;case 2:this.z=n;break;default:throw new Error("THREE.Vector3: index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("THREE.Vector3: index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this.z=e.z+n.z,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this.z+=e.z*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this.z=e.z-n.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,n){return this.x=e.x*n.x,this.y=e.y*n.y,this.z=e.z*n.z,this}applyEuler(e){return this.applyQuaternion(nm.setFromEuler(e))}applyAxisAngle(e,n){return this.applyQuaternion(nm.setFromAxisAngle(e,n))}applyMatrix3(e){const n=this.x,i=this.y,r=this.z,s=e.elements;return this.x=s[0]*n+s[3]*i+s[6]*r,this.y=s[1]*n+s[4]*i+s[7]*r,this.z=s[2]*n+s[5]*i+s[8]*r,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){const n=this.x,i=this.y,r=this.z,s=e.elements,a=1/(s[3]*n+s[7]*i+s[11]*r+s[15]);return this.x=(s[0]*n+s[4]*i+s[8]*r+s[12])*a,this.y=(s[1]*n+s[5]*i+s[9]*r+s[13])*a,this.z=(s[2]*n+s[6]*i+s[10]*r+s[14])*a,this}applyQuaternion(e){const n=this.x,i=this.y,r=this.z,s=e.x,a=e.y,o=e.z,c=e.w,l=2*(a*r-o*i),h=2*(o*n-s*r),f=2*(s*i-a*n);return this.x=n+c*l+a*f-o*h,this.y=i+c*h+o*l-s*f,this.z=r+c*f+s*h-a*l,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){const n=this.x,i=this.y,r=this.z,s=e.elements;return this.x=s[0]*n+s[4]*i+s[8]*r,this.y=s[1]*n+s[5]*i+s[9]*r,this.z=s[2]*n+s[6]*i+s[10]*r,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,n){return this.x=it(this.x,e.x,n.x),this.y=it(this.y,e.y,n.y),this.z=it(this.z,e.z,n.z),this}clampScalar(e,n){return this.x=it(this.x,e,n),this.y=it(this.y,e,n),this.z=it(this.z,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(it(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this.z+=(e.z-this.z)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this.z=e.z+(n.z-e.z)*i,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,n){const i=e.x,r=e.y,s=e.z,a=n.x,o=n.y,c=n.z;return this.x=r*c-s*o,this.y=s*a-i*c,this.z=i*o-r*a,this}projectOnVector(e){const n=e.lengthSq();if(n===0)return this.set(0,0,0);const i=e.dot(this)/n;return this.copy(e).multiplyScalar(i)}projectOnPlane(e){return Zc.copy(this).projectOnVector(e),this.sub(Zc)}reflect(e){return this.sub(Zc.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){const n=Math.sqrt(this.lengthSq()*e.lengthSq());if(n===0)return Math.PI/2;const i=this.dot(e)/n;return Math.acos(it(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const n=this.x-e.x,i=this.y-e.y,r=this.z-e.z;return n*n+i*i+r*r}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,n,i){const r=Math.sin(n)*e;return this.x=r*Math.sin(i),this.y=Math.cos(n)*e,this.z=r*Math.cos(i),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,n,i){return this.x=e*Math.sin(n),this.y=i,this.z=e*Math.cos(n),this}setFromMatrixPosition(e){const n=e.elements;return this.x=n[12],this.y=n[13],this.z=n[14],this}setFromMatrixScale(e){const n=this.setFromMatrixColumn(e,0).length(),i=this.setFromMatrixColumn(e,1).length(),r=this.setFromMatrixColumn(e,2).length();return this.x=n,this.y=i,this.z=r,this}setFromMatrixColumn(e,n){return this.fromArray(e.elements,n*4)}setFromMatrix3Column(e,n){return this.fromArray(e.elements,n*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this.z=e[n+2],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e[n+2]=this.z,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this.z=e.getZ(n),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const e=Math.random()*Math.PI*2,n=Math.random()*2-1,i=Math.sqrt(1-n*n);return this.x=i*Math.cos(e),this.y=n,this.z=i*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}};Eh.prototype.isVector3=!0;let z=Eh;const Zc=new z,nm=new Qs,Th=class Th{constructor(e,n,i,r,s,a,o,c,l){this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,n,i,r,s,a,o,c,l)}set(e,n,i,r,s,a,o,c,l){const h=this.elements;return h[0]=e,h[1]=r,h[2]=o,h[3]=n,h[4]=s,h[5]=c,h[6]=i,h[7]=a,h[8]=l,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){const n=this.elements,i=e.elements;return n[0]=i[0],n[1]=i[1],n[2]=i[2],n[3]=i[3],n[4]=i[4],n[5]=i[5],n[6]=i[6],n[7]=i[7],n[8]=i[8],this}extractBasis(e,n,i){return e.setFromMatrix3Column(this,0),n.setFromMatrix3Column(this,1),i.setFromMatrix3Column(this,2),this}setFromMatrix4(e){const n=e.elements;return this.set(n[0],n[4],n[8],n[1],n[5],n[9],n[2],n[6],n[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,n){const i=e.elements,r=n.elements,s=this.elements,a=i[0],o=i[3],c=i[6],l=i[1],h=i[4],f=i[7],u=i[2],p=i[5],m=i[8],y=r[0],x=r[3],d=r[6],v=r[1],w=r[4],M=r[7],E=r[2],T=r[5],C=r[8];return s[0]=a*y+o*v+c*E,s[3]=a*x+o*w+c*T,s[6]=a*d+o*M+c*C,s[1]=l*y+h*v+f*E,s[4]=l*x+h*w+f*T,s[7]=l*d+h*M+f*C,s[2]=u*y+p*v+m*E,s[5]=u*x+p*w+m*T,s[8]=u*d+p*M+m*C,this}multiplyScalar(e){const n=this.elements;return n[0]*=e,n[3]*=e,n[6]*=e,n[1]*=e,n[4]*=e,n[7]*=e,n[2]*=e,n[5]*=e,n[8]*=e,this}determinant(){const e=this.elements,n=e[0],i=e[1],r=e[2],s=e[3],a=e[4],o=e[5],c=e[6],l=e[7],h=e[8];return n*a*h-n*o*l-i*s*h+i*o*c+r*s*l-r*a*c}invert(){const e=this.elements,n=e[0],i=e[1],r=e[2],s=e[3],a=e[4],o=e[5],c=e[6],l=e[7],h=e[8],f=h*a-o*l,u=o*c-h*s,p=l*s-a*c,m=n*f+i*u+r*p;if(m===0)return this.set(0,0,0,0,0,0,0,0,0);const y=1/m;return e[0]=f*y,e[1]=(r*l-h*i)*y,e[2]=(o*i-r*a)*y,e[3]=u*y,e[4]=(h*n-r*c)*y,e[5]=(r*s-o*n)*y,e[6]=p*y,e[7]=(i*c-l*n)*y,e[8]=(a*n-i*s)*y,this}transpose(){let e;const n=this.elements;return e=n[1],n[1]=n[3],n[3]=e,e=n[2],n[2]=n[6],n[6]=e,e=n[5],n[5]=n[7],n[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){const n=this.elements;return e[0]=n[0],e[1]=n[3],e[2]=n[6],e[3]=n[1],e[4]=n[4],e[5]=n[7],e[6]=n[2],e[7]=n[5],e[8]=n[8],this}setUvTransform(e,n,i,r,s,a,o){const c=Math.cos(s),l=Math.sin(s);return this.set(i*c,i*l,-i*(c*a+l*o)+a+e,-r*l,r*c,-r*(-l*a+c*o)+o+n,0,0,1),this}scale(e,n){return Ds("Matrix3: .scale() is deprecated. Use .makeScale() instead."),this.premultiply(Qc.makeScale(e,n)),this}rotate(e){return Ds("Matrix3: .rotate() is deprecated. Use .makeRotation() instead."),this.premultiply(Qc.makeRotation(-e)),this}translate(e,n){return Ds("Matrix3: .translate() is deprecated. Use .makeTranslation() instead."),this.premultiply(Qc.makeTranslation(e,n)),this}makeTranslation(e,n){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,n,0,0,1),this}makeRotation(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,-i,0,i,n,0,0,0,1),this}makeScale(e,n){return this.set(e,0,0,0,n,0,0,0,1),this}equals(e){const n=this.elements,i=e.elements;for(let r=0;r<9;r++)if(n[r]!==i[r])return!1;return!0}fromArray(e,n=0){for(let i=0;i<9;i++)this.elements[i]=e[i+n];return this}toArray(e=[],n=0){const i=this.elements;return e[n]=i[0],e[n+1]=i[1],e[n+2]=i[2],e[n+3]=i[3],e[n+4]=i[4],e[n+5]=i[5],e[n+6]=i[6],e[n+7]=i[7],e[n+8]=i[8],e}clone(){return new this.constructor().fromArray(this.elements)}};Th.prototype.isMatrix3=!0;let Ye=Th;const Qc=new Ye,im=new Ye().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),rm=new Ye().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function jS(){const t={enabled:!0,workingColorSpace:jl,spaces:{},convert:function(r,s,a){return this.enabled===!1||s===a||!s||!a||(this.spaces[s].transfer===ut&&(r.r=Ni(r.r),r.g=Ni(r.g),r.b=Ni(r.b)),this.spaces[s].primaries!==this.spaces[a].primaries&&(r.applyMatrix3(this.spaces[s].toXYZ),r.applyMatrix3(this.spaces[a].fromXYZ)),this.spaces[a].transfer===ut&&(r.r=Is(r.r),r.g=Is(r.g),r.b=Is(r.b))),r},workingToColorSpace:function(r,s){return this.convert(r,this.workingColorSpace,s)},colorSpaceToWorking:function(r,s){return this.convert(r,s,this.workingColorSpace)},getPrimaries:function(r){return this.spaces[r].primaries},getTransfer:function(r){return r===er?Xl:this.spaces[r].transfer},getToneMappingMode:function(r){return this.spaces[r].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(r,s=this.workingColorSpace){return r.fromArray(this.spaces[s].luminanceCoefficients)},define:function(r){Object.assign(this.spaces,r)},_getMatrix:function(r,s,a){return r.copy(this.spaces[s].toXYZ).multiply(this.spaces[a].fromXYZ)},_getDrawingBufferColorSpace:function(r){return this.spaces[r].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(r=this.workingColorSpace){return this.spaces[r].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(r,s){return Ds("ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),t.workingToColorSpace(r,s)},toWorkingColorSpace:function(r,s){return Ds("ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),t.colorSpaceToWorking(r,s)}},e=[.64,.33,.3,.6,.15,.06],n=[.2126,.7152,.0722],i=[.3127,.329];return t.define({[jl]:{primaries:e,whitePoint:i,transfer:Xl,toXYZ:im,fromXYZ:rm,luminanceCoefficients:n,workingColorSpaceConfig:{unpackColorSpace:Nn},outputColorSpaceConfig:{drawingBufferColorSpace:Nn}},[Nn]:{primaries:e,whitePoint:i,transfer:ut,toXYZ:im,fromXYZ:rm,luminanceCoefficients:n,outputColorSpaceConfig:{drawingBufferColorSpace:Nn}}}),t}const rt=jS();function Ni(t){return t<.04045?t*.0773993808:Math.pow(t*.9478672986+.0521327014,2.4)}function Is(t){return t<.0031308?t*12.92:1.055*Math.pow(t,.41666)-.055}let Jr;class XS{static getDataURL(e,n="image/png"){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let i;if(e instanceof HTMLCanvasElement)i=e;else{Jr===void 0&&(Jr=ql("canvas")),Jr.width=e.width,Jr.height=e.height;const r=Jr.getContext("2d");e instanceof ImageData?r.putImageData(e,0,0):r.drawImage(e,0,0,e.width,e.height),i=Jr}return i.toDataURL(n)}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){const n=ql("canvas");n.width=e.width,n.height=e.height;const i=n.getContext("2d");i.drawImage(e,0,0,e.width,e.height);const r=i.getImageData(0,0,e.width,e.height),s=r.data;for(let a=0;a<s.length;a++)s[a]=Ni(s[a]/255)*255;return i.putImageData(r,0,0),n}else if(e.data){const n=e.data.slice(0);for(let i=0;i<n.length;i++)n instanceof Uint8Array||n instanceof Uint8ClampedArray?n[i]=Math.floor(Ni(n[i]/255)*255):n[i]=Ni(n[i]);return{data:n,width:e.width,height:e.height}}else return We("ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}}let $S=0;class xh{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:$S++}),this.uuid=Zs(),this.data=e,this.dataReady=!0,this.version=0}getSize(e){const n=this.data;return typeof HTMLVideoElement<"u"&&n instanceof HTMLVideoElement?e.set(n.videoWidth,n.videoHeight,0):typeof VideoFrame<"u"&&n instanceof VideoFrame?e.set(n.displayWidth,n.displayHeight,0):n!==null?e.set(n.width,n.height,n.depth||0):e.set(0,0,0),e}set needsUpdate(e){e===!0&&this.version++}toJSON(e){const n=e===void 0||typeof e=="string";if(!n&&e.images[this.uuid]!==void 0)return e.images[this.uuid];const i={uuid:this.uuid,url:""},r=this.data;if(r!==null){let s;if(Array.isArray(r)){s=[];for(let a=0,o=r.length;a<o;a++)r[a].isDataTexture?s.push(Jc(r[a].image)):s.push(Jc(r[a]))}else s=Jc(r);i.url=s}return n||(e.images[this.uuid]=i),i}}function Jc(t){return typeof HTMLImageElement<"u"&&t instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&t instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&t instanceof ImageBitmap?XS.getDataURL(t):t.data?{data:Array.from(t.data),width:t.width,height:t.height,type:t.data.constructor.name}:(We("Texture: Unable to serialize Texture."),{})}let qS=0;const eu=new z;class an extends qr{constructor(e=an.DEFAULT_IMAGE,n=an.DEFAULT_MAPPING,i=Ai,r=Ai,s=Jt,a=Dr,o=qn,c=In,l=an.DEFAULT_ANISOTROPY,h=er){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:qS++}),this.uuid=Zs(),this.name="",this.source=new xh(e),this.mipmaps=[],this.mapping=n,this.channel=0,this.wrapS=i,this.wrapT=r,this.magFilter=s,this.minFilter=a,this.anisotropy=l,this.format=o,this.internalFormat=null,this.type=c,this.offset=new st(0,0),this.repeat=new st(1,1),this.center=new st(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new Ye,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(e&&e.depth&&e.depth>1),this.pmremVersion=0,this.normalized=!1}get width(){return this.source.getSize(eu).x}get height(){return this.source.getSize(eu).y}get depth(){return this.source.getSize(eu).z}get image(){return this.source.data}set image(e){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(e,n){this.updateRanges.push({start:e,count:n})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.normalized=e.normalized,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.renderTarget=e.renderTarget,this.isRenderTargetTexture=e.isRenderTargetTexture,this.isArrayTexture=e.isArrayTexture,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}setValues(e){for(const n in e){const i=e[n];if(i===void 0){We(`Texture.setValues(): parameter '${n}' has value of undefined.`);continue}const r=this[n];if(r===void 0){We(`Texture.setValues(): property '${n}' does not exist.`);continue}r&&i&&r.isVector2&&i.isVector2||r&&i&&r.isVector3&&i.isVector3||r&&i&&r.isMatrix3&&i.isMatrix3?r.copy(i):this[n]=i}}toJSON(e){const n=e===void 0||typeof e=="string";if(!n&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];const i={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,normalized:this.normalized,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(i.userData=this.userData),n||(e.textures[this.uuid]=i),i}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==bx)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case Ad:e.x=e.x-Math.floor(e.x);break;case Ai:e.x=e.x<0?0:1;break;case Cd:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case Ad:e.y=e.y-Math.floor(e.y);break;case Ai:e.y=e.y<0?0:1;break;case Cd:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}}an.DEFAULT_IMAGE=null;an.DEFAULT_MAPPING=bx;an.DEFAULT_ANISOTROPY=1;const bh=class bh{constructor(e=0,n=0,i=0,r=1){this.x=e,this.y=n,this.z=i,this.w=r}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,n,i,r){return this.x=e,this.y=n,this.z=i,this.w=r,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;case 2:this.z=n;break;case 3:this.w=n;break;default:throw new Error("THREE.Vector4: index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("THREE.Vector4: index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this.z=e.z+n.z,this.w=e.w+n.w,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this.z+=e.z*n,this.w+=e.w*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this.z=e.z-n.z,this.w=e.w-n.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){const n=this.x,i=this.y,r=this.z,s=this.w,a=e.elements;return this.x=a[0]*n+a[4]*i+a[8]*r+a[12]*s,this.y=a[1]*n+a[5]*i+a[9]*r+a[13]*s,this.z=a[2]*n+a[6]*i+a[10]*r+a[14]*s,this.w=a[3]*n+a[7]*i+a[11]*r+a[15]*s,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);const n=Math.sqrt(1-e.w*e.w);return n<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/n,this.y=e.y/n,this.z=e.z/n),this}setAxisAngleFromRotationMatrix(e){let n,i,r,s;const c=e.elements,l=c[0],h=c[4],f=c[8],u=c[1],p=c[5],m=c[9],y=c[2],x=c[6],d=c[10];if(Math.abs(h-u)<.01&&Math.abs(f-y)<.01&&Math.abs(m-x)<.01){if(Math.abs(h+u)<.1&&Math.abs(f+y)<.1&&Math.abs(m+x)<.1&&Math.abs(l+p+d-3)<.1)return this.set(1,0,0,0),this;n=Math.PI;const w=(l+1)/2,M=(p+1)/2,E=(d+1)/2,T=(h+u)/4,C=(f+y)/4,_=(m+x)/4;return w>M&&w>E?w<.01?(i=0,r=.707106781,s=.707106781):(i=Math.sqrt(w),r=T/i,s=C/i):M>E?M<.01?(i=.707106781,r=0,s=.707106781):(r=Math.sqrt(M),i=T/r,s=_/r):E<.01?(i=.707106781,r=.707106781,s=0):(s=Math.sqrt(E),i=C/s,r=_/s),this.set(i,r,s,n),this}let v=Math.sqrt((x-m)*(x-m)+(f-y)*(f-y)+(u-h)*(u-h));return Math.abs(v)<.001&&(v=1),this.x=(x-m)/v,this.y=(f-y)/v,this.z=(u-h)/v,this.w=Math.acos((l+p+d-1)/2),this}setFromMatrixPosition(e){const n=e.elements;return this.x=n[12],this.y=n[13],this.z=n[14],this.w=n[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,n){return this.x=it(this.x,e.x,n.x),this.y=it(this.y,e.y,n.y),this.z=it(this.z,e.z,n.z),this.w=it(this.w,e.w,n.w),this}clampScalar(e,n){return this.x=it(this.x,e,n),this.y=it(this.y,e,n),this.z=it(this.z,e,n),this.w=it(this.w,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(it(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this.z+=(e.z-this.z)*n,this.w+=(e.w-this.w)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this.z=e.z+(n.z-e.z)*i,this.w=e.w+(n.w-e.w)*i,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this.z=e[n+2],this.w=e[n+3],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e[n+2]=this.z,e[n+3]=this.w,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this.z=e.getZ(n),this.w=e.getW(n),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}};bh.prototype.isVector4=!0;let Ct=bh;class YS extends qr{constructor(e=1,n=1,i={}){super(),i=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Jt,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1,useArrayDepthTexture:!1},i),this.isRenderTarget=!0,this.width=e,this.height=n,this.depth=i.depth,this.scissor=new Ct(0,0,e,n),this.scissorTest=!1,this.viewport=new Ct(0,0,e,n),this.textures=[];const r={width:e,height:n,depth:i.depth},s=new an(r),a=i.count;for(let o=0;o<a;o++)this.textures[o]=s.clone(),this.textures[o].isRenderTargetTexture=!0,this.textures[o].renderTarget=this;this._setTextureOptions(i),this.depthBuffer=i.depthBuffer,this.stencilBuffer=i.stencilBuffer,this.resolveDepthBuffer=i.resolveDepthBuffer,this.resolveStencilBuffer=i.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=i.depthTexture,this.samples=i.samples,this.multiview=i.multiview,this.useArrayDepthTexture=i.useArrayDepthTexture}_setTextureOptions(e={}){const n={minFilter:Jt,generateMipmaps:!1,flipY:!1,internalFormat:null};e.mapping!==void 0&&(n.mapping=e.mapping),e.wrapS!==void 0&&(n.wrapS=e.wrapS),e.wrapT!==void 0&&(n.wrapT=e.wrapT),e.wrapR!==void 0&&(n.wrapR=e.wrapR),e.magFilter!==void 0&&(n.magFilter=e.magFilter),e.minFilter!==void 0&&(n.minFilter=e.minFilter),e.format!==void 0&&(n.format=e.format),e.type!==void 0&&(n.type=e.type),e.anisotropy!==void 0&&(n.anisotropy=e.anisotropy),e.colorSpace!==void 0&&(n.colorSpace=e.colorSpace),e.flipY!==void 0&&(n.flipY=e.flipY),e.generateMipmaps!==void 0&&(n.generateMipmaps=e.generateMipmaps),e.internalFormat!==void 0&&(n.internalFormat=e.internalFormat);for(let i=0;i<this.textures.length;i++)this.textures[i].setValues(n)}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}set depthTexture(e){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),e!==null&&(e.renderTarget=this),this._depthTexture=e}get depthTexture(){return this._depthTexture}setSize(e,n,i=1){if(this.width!==e||this.height!==n||this.depth!==i){this.width=e,this.height=n,this.depth=i;for(let r=0,s=this.textures.length;r<s;r++)this.textures[r].image.width=e,this.textures[r].image.height=n,this.textures[r].image.depth=i,this.textures[r].isData3DTexture!==!0&&(this.textures[r].isArrayTexture=this.textures[r].image.depth>1);this.dispose()}this.viewport.set(0,0,e,n),this.scissor.set(0,0,e,n)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let n=0,i=e.textures.length;n<i;n++){this.textures[n]=e.textures[n].clone(),this.textures[n].isRenderTargetTexture=!0,this.textures[n].renderTarget=this;const r=Object.assign({},e.textures[n].image);this.textures[n].source=new xh(r)}return this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this.multiview=e.multiview,this.useArrayDepthTexture=e.useArrayDepthTexture,this}dispose(){this.dispatchEvent({type:"dispose"})}}class mi extends YS{constructor(e=1,n=1,i={}){super(e,n,i),this.isWebGLRenderTarget=!0}}class Ux extends an{constructor(e=null,n=1,i=1,r=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:n,height:i,depth:r},this.magFilter=Wt,this.minFilter=Wt,this.wrapR=Ai,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}}class KS extends an{constructor(e=null,n=1,i=1,r=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:n,height:i,depth:r},this.magFilter=Wt,this.minFilter=Wt,this.wrapR=Ai,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}const Zl=class Zl{constructor(e,n,i,r,s,a,o,c,l,h,f,u,p,m,y,x){this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,n,i,r,s,a,o,c,l,h,f,u,p,m,y,x)}set(e,n,i,r,s,a,o,c,l,h,f,u,p,m,y,x){const d=this.elements;return d[0]=e,d[4]=n,d[8]=i,d[12]=r,d[1]=s,d[5]=a,d[9]=o,d[13]=c,d[2]=l,d[6]=h,d[10]=f,d[14]=u,d[3]=p,d[7]=m,d[11]=y,d[15]=x,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new Zl().fromArray(this.elements)}copy(e){const n=this.elements,i=e.elements;return n[0]=i[0],n[1]=i[1],n[2]=i[2],n[3]=i[3],n[4]=i[4],n[5]=i[5],n[6]=i[6],n[7]=i[7],n[8]=i[8],n[9]=i[9],n[10]=i[10],n[11]=i[11],n[12]=i[12],n[13]=i[13],n[14]=i[14],n[15]=i[15],this}copyPosition(e){const n=this.elements,i=e.elements;return n[12]=i[12],n[13]=i[13],n[14]=i[14],this}setFromMatrix3(e){const n=e.elements;return this.set(n[0],n[3],n[6],0,n[1],n[4],n[7],0,n[2],n[5],n[8],0,0,0,0,1),this}extractBasis(e,n,i){return this.determinantAffine()===0?(e.set(1,0,0),n.set(0,1,0),i.set(0,0,1),this):(e.setFromMatrixColumn(this,0),n.setFromMatrixColumn(this,1),i.setFromMatrixColumn(this,2),this)}makeBasis(e,n,i){return this.set(e.x,n.x,i.x,0,e.y,n.y,i.y,0,e.z,n.z,i.z,0,0,0,0,1),this}extractRotation(e){if(e.determinantAffine()===0)return this.identity();const n=this.elements,i=e.elements,r=1/es.setFromMatrixColumn(e,0).length(),s=1/es.setFromMatrixColumn(e,1).length(),a=1/es.setFromMatrixColumn(e,2).length();return n[0]=i[0]*r,n[1]=i[1]*r,n[2]=i[2]*r,n[3]=0,n[4]=i[4]*s,n[5]=i[5]*s,n[6]=i[6]*s,n[7]=0,n[8]=i[8]*a,n[9]=i[9]*a,n[10]=i[10]*a,n[11]=0,n[12]=0,n[13]=0,n[14]=0,n[15]=1,this}makeRotationFromEuler(e){const n=this.elements,i=e.x,r=e.y,s=e.z,a=Math.cos(i),o=Math.sin(i),c=Math.cos(r),l=Math.sin(r),h=Math.cos(s),f=Math.sin(s);if(e.order==="XYZ"){const u=a*h,p=a*f,m=o*h,y=o*f;n[0]=c*h,n[4]=-c*f,n[8]=l,n[1]=p+m*l,n[5]=u-y*l,n[9]=-o*c,n[2]=y-u*l,n[6]=m+p*l,n[10]=a*c}else if(e.order==="YXZ"){const u=c*h,p=c*f,m=l*h,y=l*f;n[0]=u+y*o,n[4]=m*o-p,n[8]=a*l,n[1]=a*f,n[5]=a*h,n[9]=-o,n[2]=p*o-m,n[6]=y+u*o,n[10]=a*c}else if(e.order==="ZXY"){const u=c*h,p=c*f,m=l*h,y=l*f;n[0]=u-y*o,n[4]=-a*f,n[8]=m+p*o,n[1]=p+m*o,n[5]=a*h,n[9]=y-u*o,n[2]=-a*l,n[6]=o,n[10]=a*c}else if(e.order==="ZYX"){const u=a*h,p=a*f,m=o*h,y=o*f;n[0]=c*h,n[4]=m*l-p,n[8]=u*l+y,n[1]=c*f,n[5]=y*l+u,n[9]=p*l-m,n[2]=-l,n[6]=o*c,n[10]=a*c}else if(e.order==="YZX"){const u=a*c,p=a*l,m=o*c,y=o*l;n[0]=c*h,n[4]=y-u*f,n[8]=m*f+p,n[1]=f,n[5]=a*h,n[9]=-o*h,n[2]=-l*h,n[6]=p*f+m,n[10]=u-y*f}else if(e.order==="XZY"){const u=a*c,p=a*l,m=o*c,y=o*l;n[0]=c*h,n[4]=-f,n[8]=l*h,n[1]=u*f+y,n[5]=a*h,n[9]=p*f-m,n[2]=m*f-p,n[6]=o*h,n[10]=y*f+u}return n[3]=0,n[7]=0,n[11]=0,n[12]=0,n[13]=0,n[14]=0,n[15]=1,this}makeRotationFromQuaternion(e){return this.compose(ZS,e,QS)}lookAt(e,n,i){const r=this.elements;return vn.subVectors(e,n),vn.lengthSq()===0&&(vn.z=1),vn.normalize(),Hi.crossVectors(i,vn),Hi.lengthSq()===0&&(Math.abs(i.z)===1?vn.x+=1e-4:vn.z+=1e-4,vn.normalize(),Hi.crossVectors(i,vn)),Hi.normalize(),Ro.crossVectors(vn,Hi),r[0]=Hi.x,r[4]=Ro.x,r[8]=vn.x,r[1]=Hi.y,r[5]=Ro.y,r[9]=vn.y,r[2]=Hi.z,r[6]=Ro.z,r[10]=vn.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,n){const i=e.elements,r=n.elements,s=this.elements,a=i[0],o=i[4],c=i[8],l=i[12],h=i[1],f=i[5],u=i[9],p=i[13],m=i[2],y=i[6],x=i[10],d=i[14],v=i[3],w=i[7],M=i[11],E=i[15],T=r[0],C=r[4],_=r[8],R=r[12],P=r[1],A=r[5],L=r[9],G=r[13],j=r[2],k=r[6],K=r[10],B=r[14],U=r[3],X=r[7],ee=r[11],ie=r[15];return s[0]=a*T+o*P+c*j+l*U,s[4]=a*C+o*A+c*k+l*X,s[8]=a*_+o*L+c*K+l*ee,s[12]=a*R+o*G+c*B+l*ie,s[1]=h*T+f*P+u*j+p*U,s[5]=h*C+f*A+u*k+p*X,s[9]=h*_+f*L+u*K+p*ee,s[13]=h*R+f*G+u*B+p*ie,s[2]=m*T+y*P+x*j+d*U,s[6]=m*C+y*A+x*k+d*X,s[10]=m*_+y*L+x*K+d*ee,s[14]=m*R+y*G+x*B+d*ie,s[3]=v*T+w*P+M*j+E*U,s[7]=v*C+w*A+M*k+E*X,s[11]=v*_+w*L+M*K+E*ee,s[15]=v*R+w*G+M*B+E*ie,this}multiplyScalar(e){const n=this.elements;return n[0]*=e,n[4]*=e,n[8]*=e,n[12]*=e,n[1]*=e,n[5]*=e,n[9]*=e,n[13]*=e,n[2]*=e,n[6]*=e,n[10]*=e,n[14]*=e,n[3]*=e,n[7]*=e,n[11]*=e,n[15]*=e,this}determinant(){const e=this.elements,n=e[0],i=e[4],r=e[8],s=e[12],a=e[1],o=e[5],c=e[9],l=e[13],h=e[2],f=e[6],u=e[10],p=e[14],m=e[3],y=e[7],x=e[11],d=e[15],v=c*p-l*u,w=o*p-l*f,M=o*u-c*f,E=a*p-l*h,T=a*u-c*h,C=a*f-o*h;return n*(y*v-x*w+d*M)-i*(m*v-x*E+d*T)+r*(m*w-y*E+d*C)-s*(m*M-y*T+x*C)}determinantAffine(){const e=this.elements,n=e[0],i=e[4],r=e[8],s=e[1],a=e[5],o=e[9],c=e[2],l=e[6],h=e[10];return n*(a*h-o*l)-i*(s*h-o*c)+r*(s*l-a*c)}transpose(){const e=this.elements;let n;return n=e[1],e[1]=e[4],e[4]=n,n=e[2],e[2]=e[8],e[8]=n,n=e[6],e[6]=e[9],e[9]=n,n=e[3],e[3]=e[12],e[12]=n,n=e[7],e[7]=e[13],e[13]=n,n=e[11],e[11]=e[14],e[14]=n,this}setPosition(e,n,i){const r=this.elements;return e.isVector3?(r[12]=e.x,r[13]=e.y,r[14]=e.z):(r[12]=e,r[13]=n,r[14]=i),this}invert(){const e=this.elements,n=e[0],i=e[1],r=e[2],s=e[3],a=e[4],o=e[5],c=e[6],l=e[7],h=e[8],f=e[9],u=e[10],p=e[11],m=e[12],y=e[13],x=e[14],d=e[15],v=n*o-i*a,w=n*c-r*a,M=n*l-s*a,E=i*c-r*o,T=i*l-s*o,C=r*l-s*c,_=h*y-f*m,R=h*x-u*m,P=h*d-p*m,A=f*x-u*y,L=f*d-p*y,G=u*d-p*x,j=v*G-w*L+M*A+E*P-T*R+C*_;if(j===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const k=1/j;return e[0]=(o*G-c*L+l*A)*k,e[1]=(r*L-i*G-s*A)*k,e[2]=(y*C-x*T+d*E)*k,e[3]=(u*T-f*C-p*E)*k,e[4]=(c*P-a*G-l*R)*k,e[5]=(n*G-r*P+s*R)*k,e[6]=(x*M-m*C-d*w)*k,e[7]=(h*C-u*M+p*w)*k,e[8]=(a*L-o*P+l*_)*k,e[9]=(i*P-n*L-s*_)*k,e[10]=(m*T-y*M+d*v)*k,e[11]=(f*M-h*T-p*v)*k,e[12]=(o*R-a*A-c*_)*k,e[13]=(n*A-i*R+r*_)*k,e[14]=(y*w-m*E-x*v)*k,e[15]=(h*E-f*w+u*v)*k,this}scale(e){const n=this.elements,i=e.x,r=e.y,s=e.z;return n[0]*=i,n[4]*=r,n[8]*=s,n[1]*=i,n[5]*=r,n[9]*=s,n[2]*=i,n[6]*=r,n[10]*=s,n[3]*=i,n[7]*=r,n[11]*=s,this}getMaxScaleOnAxis(){const e=this.elements,n=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],i=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],r=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(n,i,r))}makeTranslation(e,n,i){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,n,0,0,1,i,0,0,0,1),this}makeRotationX(e){const n=Math.cos(e),i=Math.sin(e);return this.set(1,0,0,0,0,n,-i,0,0,i,n,0,0,0,0,1),this}makeRotationY(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,0,i,0,0,1,0,0,-i,0,n,0,0,0,0,1),this}makeRotationZ(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,-i,0,0,i,n,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,n){const i=Math.cos(n),r=Math.sin(n),s=1-i,a=e.x,o=e.y,c=e.z,l=s*a,h=s*o;return this.set(l*a+i,l*o-r*c,l*c+r*o,0,l*o+r*c,h*o+i,h*c-r*a,0,l*c-r*o,h*c+r*a,s*c*c+i,0,0,0,0,1),this}makeScale(e,n,i){return this.set(e,0,0,0,0,n,0,0,0,0,i,0,0,0,0,1),this}makeShear(e,n,i,r,s,a){return this.set(1,i,s,0,e,1,a,0,n,r,1,0,0,0,0,1),this}compose(e,n,i){const r=this.elements,s=n._x,a=n._y,o=n._z,c=n._w,l=s+s,h=a+a,f=o+o,u=s*l,p=s*h,m=s*f,y=a*h,x=a*f,d=o*f,v=c*l,w=c*h,M=c*f,E=i.x,T=i.y,C=i.z;return r[0]=(1-(y+d))*E,r[1]=(p+M)*E,r[2]=(m-w)*E,r[3]=0,r[4]=(p-M)*T,r[5]=(1-(u+d))*T,r[6]=(x+v)*T,r[7]=0,r[8]=(m+w)*C,r[9]=(x-v)*C,r[10]=(1-(u+y))*C,r[11]=0,r[12]=e.x,r[13]=e.y,r[14]=e.z,r[15]=1,this}decompose(e,n,i){const r=this.elements;e.x=r[12],e.y=r[13],e.z=r[14];const s=this.determinantAffine();if(s===0)return i.set(1,1,1),n.identity(),this;let a=es.set(r[0],r[1],r[2]).length();const o=es.set(r[4],r[5],r[6]).length(),c=es.set(r[8],r[9],r[10]).length();s<0&&(a=-a),Vn.copy(this);const l=1/a,h=1/o,f=1/c;return Vn.elements[0]*=l,Vn.elements[1]*=l,Vn.elements[2]*=l,Vn.elements[4]*=h,Vn.elements[5]*=h,Vn.elements[6]*=h,Vn.elements[8]*=f,Vn.elements[9]*=f,Vn.elements[10]*=f,n.setFromRotationMatrix(Vn),i.x=a,i.y=o,i.z=c,this}makePerspective(e,n,i,r,s,a,o=di,c=!1){const l=this.elements,h=2*s/(n-e),f=2*s/(i-r),u=(n+e)/(n-e),p=(i+r)/(i-r);let m,y;if(c)m=s/(a-s),y=a*s/(a-s);else if(o===di)m=-(a+s)/(a-s),y=-2*a*s/(a-s);else if(o===$l)m=-a/(a-s),y=-a*s/(a-s);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+o);return l[0]=h,l[4]=0,l[8]=u,l[12]=0,l[1]=0,l[5]=f,l[9]=p,l[13]=0,l[2]=0,l[6]=0,l[10]=m,l[14]=y,l[3]=0,l[7]=0,l[11]=-1,l[15]=0,this}makeOrthographic(e,n,i,r,s,a,o=di,c=!1){const l=this.elements,h=2/(n-e),f=2/(i-r),u=-(n+e)/(n-e),p=-(i+r)/(i-r);let m,y;if(c)m=1/(a-s),y=a/(a-s);else if(o===di)m=-2/(a-s),y=-(a+s)/(a-s);else if(o===$l)m=-1/(a-s),y=-s/(a-s);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+o);return l[0]=h,l[4]=0,l[8]=0,l[12]=u,l[1]=0,l[5]=f,l[9]=0,l[13]=p,l[2]=0,l[6]=0,l[10]=m,l[14]=y,l[3]=0,l[7]=0,l[11]=0,l[15]=1,this}equals(e){const n=this.elements,i=e.elements;for(let r=0;r<16;r++)if(n[r]!==i[r])return!1;return!0}fromArray(e,n=0){for(let i=0;i<16;i++)this.elements[i]=e[i+n];return this}toArray(e=[],n=0){const i=this.elements;return e[n]=i[0],e[n+1]=i[1],e[n+2]=i[2],e[n+3]=i[3],e[n+4]=i[4],e[n+5]=i[5],e[n+6]=i[6],e[n+7]=i[7],e[n+8]=i[8],e[n+9]=i[9],e[n+10]=i[10],e[n+11]=i[11],e[n+12]=i[12],e[n+13]=i[13],e[n+14]=i[14],e[n+15]=i[15],e}};Zl.prototype.isMatrix4=!0;let Lt=Zl;const es=new z,Vn=new Lt,ZS=new z(0,0,0),QS=new z(1,1,1),Hi=new z,Ro=new z,vn=new z,sm=new Lt,am=new Qs;class Wr{constructor(e=0,n=0,i=0,r=Wr.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=n,this._z=i,this._order=r}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,n,i,r=this._order){return this._x=e,this._y=n,this._z=i,this._order=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,n=this._order,i=!0){const r=e.elements,s=r[0],a=r[4],o=r[8],c=r[1],l=r[5],h=r[9],f=r[2],u=r[6],p=r[10];switch(n){case"XYZ":this._y=Math.asin(it(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(-h,p),this._z=Math.atan2(-a,s)):(this._x=Math.atan2(u,l),this._z=0);break;case"YXZ":this._x=Math.asin(-it(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(o,p),this._z=Math.atan2(c,l)):(this._y=Math.atan2(-f,s),this._z=0);break;case"ZXY":this._x=Math.asin(it(u,-1,1)),Math.abs(u)<.9999999?(this._y=Math.atan2(-f,p),this._z=Math.atan2(-a,l)):(this._y=0,this._z=Math.atan2(c,s));break;case"ZYX":this._y=Math.asin(-it(f,-1,1)),Math.abs(f)<.9999999?(this._x=Math.atan2(u,p),this._z=Math.atan2(c,s)):(this._x=0,this._z=Math.atan2(-a,l));break;case"YZX":this._z=Math.asin(it(c,-1,1)),Math.abs(c)<.9999999?(this._x=Math.atan2(-h,l),this._y=Math.atan2(-f,s)):(this._x=0,this._y=Math.atan2(o,p));break;case"XZY":this._z=Math.asin(-it(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(u,l),this._y=Math.atan2(o,s)):(this._x=Math.atan2(-h,p),this._y=0);break;default:We("Euler: .setFromRotationMatrix() encountered an unknown order: "+n)}return this._order=n,i===!0&&this._onChangeCallback(),this}setFromQuaternion(e,n,i){return sm.makeRotationFromQuaternion(e),this.setFromRotationMatrix(sm,n,i)}setFromVector3(e,n=this._order){return this.set(e.x,e.y,e.z,n)}reorder(e){return am.setFromEuler(this),this.setFromQuaternion(am,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],n=0){return e[n]=this._x,e[n+1]=this._y,e[n+2]=this._z,e[n+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}Wr.DEFAULT_ORDER="XYZ";class Fx{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}}let JS=0;const om=new z,ts=new Qs,vi=new Lt,No=new z,la=new z,e1=new z,t1=new Qs,lm=new z(1,0,0),cm=new z(0,1,0),um=new z(0,0,1),dm={type:"added"},n1={type:"removed"},ns={type:"childadded",child:null},tu={type:"childremoved",child:null};class gn extends qr{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:JS++}),this.uuid=Zs(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=gn.DEFAULT_UP.clone();const e=new z,n=new Wr,i=new Qs,r=new z(1,1,1);function s(){i.setFromEuler(n,!1)}function a(){n.setFromQuaternion(i,void 0,!1)}n._onChange(s),i._onChange(a),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:n},quaternion:{configurable:!0,enumerable:!0,value:i},scale:{configurable:!0,enumerable:!0,value:r},modelViewMatrix:{value:new Lt},normalMatrix:{value:new Ye}}),this.matrix=new Lt,this.matrixWorld=new Lt,this.matrixAutoUpdate=gn.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=gn.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new Fx,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.static=!1,this.userData={},this.pivot=null}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,n){this.quaternion.setFromAxisAngle(e,n)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,n){return ts.setFromAxisAngle(e,n),this.quaternion.multiply(ts),this}rotateOnWorldAxis(e,n){return ts.setFromAxisAngle(e,n),this.quaternion.premultiply(ts),this}rotateX(e){return this.rotateOnAxis(lm,e)}rotateY(e){return this.rotateOnAxis(cm,e)}rotateZ(e){return this.rotateOnAxis(um,e)}translateOnAxis(e,n){return om.copy(e).applyQuaternion(this.quaternion),this.position.add(om.multiplyScalar(n)),this}translateX(e){return this.translateOnAxis(lm,e)}translateY(e){return this.translateOnAxis(cm,e)}translateZ(e){return this.translateOnAxis(um,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(vi.copy(this.matrixWorld).invert())}lookAt(e,n,i){e.isVector3?No.copy(e):No.set(e,n,i);const r=this.parent;this.updateWorldMatrix(!0,!1),la.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?vi.lookAt(la,No,this.up):vi.lookAt(No,la,this.up),this.quaternion.setFromRotationMatrix(vi),r&&(vi.extractRotation(r.matrixWorld),ts.setFromRotationMatrix(vi),this.quaternion.premultiply(ts.invert()))}add(e){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.add(arguments[n]);return this}return e===this?(lt("Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(dm),ns.child=e,this.dispatchEvent(ns),ns.child=null):lt("Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let i=0;i<arguments.length;i++)this.remove(arguments[i]);return this}const n=this.children.indexOf(e);return n!==-1&&(e.parent=null,this.children.splice(n,1),e.dispatchEvent(n1),tu.child=e,this.dispatchEvent(tu),tu.child=null),this}removeFromParent(){const e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),vi.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),vi.multiply(e.parent.matrixWorld)),e.applyMatrix4(vi),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(dm),ns.child=e,this.dispatchEvent(ns),ns.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,n){if(this[e]===n)return this;for(let i=0,r=this.children.length;i<r;i++){const a=this.children[i].getObjectByProperty(e,n);if(a!==void 0)return a}}getObjectsByProperty(e,n,i=[]){this[e]===n&&i.push(this);const r=this.children;for(let s=0,a=r.length;s<a;s++)r[s].getObjectsByProperty(e,n,i);return i}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(la,e,e1),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(la,t1,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);const n=this.matrixWorld.elements;return e.set(n[8],n[9],n[10]).normalize()}raycast(){}traverse(e){e(this);const n=this.children;for(let i=0,r=n.length;i<r;i++)n[i].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);const n=this.children;for(let i=0,r=n.length;i<r;i++)n[i].traverseVisible(e)}traverseAncestors(e){const n=this.parent;n!==null&&(e(n),n.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale);const e=this.pivot;if(e!==null){const n=e.x,i=e.y,r=e.z,s=this.matrix.elements;s[12]+=n-s[0]*n-s[4]*i-s[8]*r,s[13]+=i-s[1]*n-s[5]*i-s[9]*r,s[14]+=r-s[2]*n-s[6]*i-s[10]*r}this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);const n=this.children;for(let i=0,r=n.length;i<r;i++)n[i].updateMatrixWorld(e)}updateWorldMatrix(e,n,i=!1){const r=this.parent;if(e===!0&&r!==null&&r.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||i)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,i=!0),n===!0){const s=this.children;for(let a=0,o=s.length;a<o;a++)s[a].updateWorldMatrix(!1,!0,i)}}toJSON(e){const n=e===void 0||typeof e=="string",i={};n&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},i.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});const r={};r.uuid=this.uuid,r.type=this.type,this.name!==""&&(r.name=this.name),this.castShadow===!0&&(r.castShadow=!0),this.receiveShadow===!0&&(r.receiveShadow=!0),this.visible===!1&&(r.visible=!1),this.frustumCulled===!1&&(r.frustumCulled=!1),this.renderOrder!==0&&(r.renderOrder=this.renderOrder),this.static!==!1&&(r.static=this.static),Object.keys(this.userData).length>0&&(r.userData=this.userData),r.layers=this.layers.mask,r.matrix=this.matrix.toArray(),r.up=this.up.toArray(),this.pivot!==null&&(r.pivot=this.pivot.toArray()),this.matrixAutoUpdate===!1&&(r.matrixAutoUpdate=!1),this.morphTargetDictionary!==void 0&&(r.morphTargetDictionary=Object.assign({},this.morphTargetDictionary)),this.morphTargetInfluences!==void 0&&(r.morphTargetInfluences=this.morphTargetInfluences.slice()),this.isInstancedMesh&&(r.type="InstancedMesh",r.count=this.count,r.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(r.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(r.type="BatchedMesh",r.perObjectFrustumCulled=this.perObjectFrustumCulled,r.sortObjects=this.sortObjects,r.drawRanges=this._drawRanges,r.reservedRanges=this._reservedRanges,r.geometryInfo=this._geometryInfo.map(o=>({...o,boundingBox:o.boundingBox?o.boundingBox.toJSON():void 0,boundingSphere:o.boundingSphere?o.boundingSphere.toJSON():void 0})),r.instanceInfo=this._instanceInfo.map(o=>({...o})),r.availableInstanceIds=this._availableInstanceIds.slice(),r.availableGeometryIds=this._availableGeometryIds.slice(),r.nextIndexStart=this._nextIndexStart,r.nextVertexStart=this._nextVertexStart,r.geometryCount=this._geometryCount,r.maxInstanceCount=this._maxInstanceCount,r.maxVertexCount=this._maxVertexCount,r.maxIndexCount=this._maxIndexCount,r.geometryInitialized=this._geometryInitialized,r.matricesTexture=this._matricesTexture.toJSON(e),r.indirectTexture=this._indirectTexture.toJSON(e),this._colorsTexture!==null&&(r.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(r.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(r.boundingBox=this.boundingBox.toJSON()));function s(o,c){return o[c.uuid]===void 0&&(o[c.uuid]=c.toJSON(e)),c.uuid}if(this.isScene)this.background&&(this.background.isColor?r.background=this.background.toJSON():this.background.isTexture&&(r.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(r.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){r.geometry=s(e.geometries,this.geometry);const o=this.geometry.parameters;if(o!==void 0&&o.shapes!==void 0){const c=o.shapes;if(Array.isArray(c))for(let l=0,h=c.length;l<h;l++){const f=c[l];s(e.shapes,f)}else s(e.shapes,c)}}if(this.isSkinnedMesh&&(r.bindMode=this.bindMode,r.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(s(e.skeletons,this.skeleton),r.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const o=[];for(let c=0,l=this.material.length;c<l;c++)o.push(s(e.materials,this.material[c]));r.material=o}else r.material=s(e.materials,this.material);if(this.children.length>0){r.children=[];for(let o=0;o<this.children.length;o++)r.children.push(this.children[o].toJSON(e).object)}if(this.animations.length>0){r.animations=[];for(let o=0;o<this.animations.length;o++){const c=this.animations[o];r.animations.push(s(e.animations,c))}}if(n){const o=a(e.geometries),c=a(e.materials),l=a(e.textures),h=a(e.images),f=a(e.shapes),u=a(e.skeletons),p=a(e.animations),m=a(e.nodes);o.length>0&&(i.geometries=o),c.length>0&&(i.materials=c),l.length>0&&(i.textures=l),h.length>0&&(i.images=h),f.length>0&&(i.shapes=f),u.length>0&&(i.skeletons=u),p.length>0&&(i.animations=p),m.length>0&&(i.nodes=m)}return i.object=r,i;function a(o){const c=[];for(const l in o){const h=o[l];delete h.metadata,c.push(h)}return c}}clone(e){return new this.constructor().copy(this,e)}copy(e,n=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.pivot=e.pivot!==null?e.pivot.clone():null,this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.static=e.static,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),n===!0)for(let i=0;i<e.children.length;i++){const r=e.children[i];this.add(r.clone())}return this}}gn.DEFAULT_UP=new z(0,1,0);gn.DEFAULT_MATRIX_AUTO_UPDATE=!0;gn.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;class Po extends gn{constructor(){super(),this.isGroup=!0,this.type="Group"}}const i1={type:"move"};class nu{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new Po,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new Po,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new z,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new z),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new Po,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new z,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new z,this._grip.eventsEnabled=!1),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){const n=this._hand;if(n)for(const i of e.hand.values())this._getHandJoint(n,i)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,n,i){let r=null,s=null,a=null;const o=this._targetRay,c=this._grip,l=this._hand;if(e&&n.session.visibilityState!=="visible-blurred"){if(l&&e.hand){a=!0;for(const y of e.hand.values()){const x=n.getJointPose(y,i),d=this._getHandJoint(l,y);x!==null&&(d.matrix.fromArray(x.transform.matrix),d.matrix.decompose(d.position,d.rotation,d.scale),d.matrixWorldNeedsUpdate=!0,d.jointRadius=x.radius),d.visible=x!==null}const h=l.joints["index-finger-tip"],f=l.joints["thumb-tip"],u=h.position.distanceTo(f.position),p=.02,m=.005;l.inputState.pinching&&u>p+m?(l.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!l.inputState.pinching&&u<=p-m&&(l.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else c!==null&&e.gripSpace&&(s=n.getPose(e.gripSpace,i),s!==null&&(c.matrix.fromArray(s.transform.matrix),c.matrix.decompose(c.position,c.rotation,c.scale),c.matrixWorldNeedsUpdate=!0,s.linearVelocity?(c.hasLinearVelocity=!0,c.linearVelocity.copy(s.linearVelocity)):c.hasLinearVelocity=!1,s.angularVelocity?(c.hasAngularVelocity=!0,c.angularVelocity.copy(s.angularVelocity)):c.hasAngularVelocity=!1,c.eventsEnabled&&c.dispatchEvent({type:"gripUpdated",data:e,target:this})));o!==null&&(r=n.getPose(e.targetRaySpace,i),r===null&&s!==null&&(r=s),r!==null&&(o.matrix.fromArray(r.transform.matrix),o.matrix.decompose(o.position,o.rotation,o.scale),o.matrixWorldNeedsUpdate=!0,r.linearVelocity?(o.hasLinearVelocity=!0,o.linearVelocity.copy(r.linearVelocity)):o.hasLinearVelocity=!1,r.angularVelocity?(o.hasAngularVelocity=!0,o.angularVelocity.copy(r.angularVelocity)):o.hasAngularVelocity=!1,this.dispatchEvent(i1)))}return o!==null&&(o.visible=r!==null),c!==null&&(c.visible=s!==null),l!==null&&(l.visible=a!==null),this}_getHandJoint(e,n){if(e.joints[n.jointName]===void 0){const i=new Po;i.matrixAutoUpdate=!1,i.visible=!1,e.joints[n.jointName]=i,e.add(i)}return e.joints[n.jointName]}}const kx={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},Wi={h:0,s:0,l:0},Lo={h:0,s:0,l:0};function iu(t,e,n){return n<0&&(n+=1),n>1&&(n-=1),n<1/6?t+(e-t)*6*n:n<1/2?e:n<2/3?t+(e-t)*6*(2/3-n):t}class tt{constructor(e,n,i){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,n,i)}set(e,n,i){if(n===void 0&&i===void 0){const r=e;r&&r.isColor?this.copy(r):typeof r=="number"?this.setHex(r):typeof r=="string"&&this.setStyle(r)}else this.setRGB(e,n,i);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,n=Nn){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,rt.colorSpaceToWorking(this,n),this}setRGB(e,n,i,r=rt.workingColorSpace){return this.r=e,this.g=n,this.b=i,rt.colorSpaceToWorking(this,r),this}setHSL(e,n,i,r=rt.workingColorSpace){if(e=gh(e,1),n=it(n,0,1),i=it(i,0,1),n===0)this.r=this.g=this.b=i;else{const s=i<=.5?i*(1+n):i+n-i*n,a=2*i-s;this.r=iu(a,s,e+1/3),this.g=iu(a,s,e),this.b=iu(a,s,e-1/3)}return rt.colorSpaceToWorking(this,r),this}setStyle(e,n=Nn){function i(s){s!==void 0&&parseFloat(s)<1&&We("Color: Alpha component of "+e+" will be ignored.")}let r;if(r=/^(\w+)\(([^\)]*)\)/.exec(e)){let s;const a=r[1],o=r[2];switch(a){case"rgb":case"rgba":if(s=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setRGB(Math.min(255,parseInt(s[1],10))/255,Math.min(255,parseInt(s[2],10))/255,Math.min(255,parseInt(s[3],10))/255,n);if(s=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setRGB(Math.min(100,parseInt(s[1],10))/100,Math.min(100,parseInt(s[2],10))/100,Math.min(100,parseInt(s[3],10))/100,n);break;case"hsl":case"hsla":if(s=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setHSL(parseFloat(s[1])/360,parseFloat(s[2])/100,parseFloat(s[3])/100,n);break;default:We("Color: Unknown color model "+e)}}else if(r=/^\#([A-Fa-f\d]+)$/.exec(e)){const s=r[1],a=s.length;if(a===3)return this.setRGB(parseInt(s.charAt(0),16)/15,parseInt(s.charAt(1),16)/15,parseInt(s.charAt(2),16)/15,n);if(a===6)return this.setHex(parseInt(s,16),n);We("Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,n);return this}setColorName(e,n=Nn){const i=kx[e.toLowerCase()];return i!==void 0?this.setHex(i,n):We("Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=Ni(e.r),this.g=Ni(e.g),this.b=Ni(e.b),this}copyLinearToSRGB(e){return this.r=Is(e.r),this.g=Is(e.g),this.b=Is(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=Nn){return rt.workingToColorSpace(Zt.copy(this),e),Math.round(it(Zt.r*255,0,255))*65536+Math.round(it(Zt.g*255,0,255))*256+Math.round(it(Zt.b*255,0,255))}getHexString(e=Nn){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,n=rt.workingColorSpace){rt.workingToColorSpace(Zt.copy(this),n);const i=Zt.r,r=Zt.g,s=Zt.b,a=Math.max(i,r,s),o=Math.min(i,r,s);let c,l;const h=(o+a)/2;if(o===a)c=0,l=0;else{const f=a-o;switch(l=h<=.5?f/(a+o):f/(2-a-o),a){case i:c=(r-s)/f+(r<s?6:0);break;case r:c=(s-i)/f+2;break;case s:c=(i-r)/f+4;break}c/=6}return e.h=c,e.s=l,e.l=h,e}getRGB(e,n=rt.workingColorSpace){return rt.workingToColorSpace(Zt.copy(this),n),e.r=Zt.r,e.g=Zt.g,e.b=Zt.b,e}getStyle(e=Nn){rt.workingToColorSpace(Zt.copy(this),e);const n=Zt.r,i=Zt.g,r=Zt.b;return e!==Nn?`color(${e} ${n.toFixed(3)} ${i.toFixed(3)} ${r.toFixed(3)})`:`rgb(${Math.round(n*255)},${Math.round(i*255)},${Math.round(r*255)})`}offsetHSL(e,n,i){return this.getHSL(Wi),this.setHSL(Wi.h+e,Wi.s+n,Wi.l+i)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,n){return this.r=e.r+n.r,this.g=e.g+n.g,this.b=e.b+n.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,n){return this.r+=(e.r-this.r)*n,this.g+=(e.g-this.g)*n,this.b+=(e.b-this.b)*n,this}lerpColors(e,n,i){return this.r=e.r+(n.r-e.r)*i,this.g=e.g+(n.g-e.g)*i,this.b=e.b+(n.b-e.b)*i,this}lerpHSL(e,n){this.getHSL(Wi),e.getHSL(Lo);const i=Pa(Wi.h,Lo.h,n),r=Pa(Wi.s,Lo.s,n),s=Pa(Wi.l,Lo.l,n);return this.setHSL(i,r,s),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){const n=this.r,i=this.g,r=this.b,s=e.elements;return this.r=s[0]*n+s[3]*i+s[6]*r,this.g=s[1]*n+s[4]*i+s[7]*r,this.b=s[2]*n+s[5]*i+s[8]*r,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,n=0){return this.r=e[n],this.g=e[n+1],this.b=e[n+2],this}toArray(e=[],n=0){return e[n]=this.r,e[n+1]=this.g,e[n+2]=this.b,e}fromBufferAttribute(e,n){return this.r=e.getX(n),this.g=e.getY(n),this.b=e.getZ(n),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const Zt=new tt;tt.NAMES=kx;class r1 extends gn{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new Wr,this.environmentIntensity=1,this.environmentRotation=new Wr,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,n){return super.copy(e,n),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){const n=super.toJSON(e);return this.fog!==null&&(n.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(n.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(n.object.backgroundIntensity=this.backgroundIntensity),n.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(n.object.environmentIntensity=this.environmentIntensity),n.object.environmentRotation=this.environmentRotation.toArray(),n}}const Gn=new z,_i=new z,ru=new z,yi=new z,is=new z,rs=new z,fm=new z,su=new z,au=new z,ou=new z,lu=new Ct,cu=new Ct,uu=new Ct;class $n{constructor(e=new z,n=new z,i=new z){this.a=e,this.b=n,this.c=i}static getNormal(e,n,i,r){r.subVectors(i,n),Gn.subVectors(e,n),r.cross(Gn);const s=r.lengthSq();return s>0?r.multiplyScalar(1/Math.sqrt(s)):r.set(0,0,0)}static getBarycoord(e,n,i,r,s){Gn.subVectors(r,n),_i.subVectors(i,n),ru.subVectors(e,n);const a=Gn.dot(Gn),o=Gn.dot(_i),c=Gn.dot(ru),l=_i.dot(_i),h=_i.dot(ru),f=a*l-o*o;if(f===0)return s.set(0,0,0),null;const u=1/f,p=(l*c-o*h)*u,m=(a*h-o*c)*u;return s.set(1-p-m,m,p)}static containsPoint(e,n,i,r){return this.getBarycoord(e,n,i,r,yi)===null?!1:yi.x>=0&&yi.y>=0&&yi.x+yi.y<=1}static getInterpolation(e,n,i,r,s,a,o,c){return this.getBarycoord(e,n,i,r,yi)===null?(c.x=0,c.y=0,"z"in c&&(c.z=0),"w"in c&&(c.w=0),null):(c.setScalar(0),c.addScaledVector(s,yi.x),c.addScaledVector(a,yi.y),c.addScaledVector(o,yi.z),c)}static getInterpolatedAttribute(e,n,i,r,s,a){return lu.setScalar(0),cu.setScalar(0),uu.setScalar(0),lu.fromBufferAttribute(e,n),cu.fromBufferAttribute(e,i),uu.fromBufferAttribute(e,r),a.setScalar(0),a.addScaledVector(lu,s.x),a.addScaledVector(cu,s.y),a.addScaledVector(uu,s.z),a}static isFrontFacing(e,n,i,r){return Gn.subVectors(i,n),_i.subVectors(e,n),Gn.cross(_i).dot(r)<0}set(e,n,i){return this.a.copy(e),this.b.copy(n),this.c.copy(i),this}setFromPointsAndIndices(e,n,i,r){return this.a.copy(e[n]),this.b.copy(e[i]),this.c.copy(e[r]),this}setFromAttributeAndIndices(e,n,i,r){return this.a.fromBufferAttribute(e,n),this.b.fromBufferAttribute(e,i),this.c.fromBufferAttribute(e,r),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return Gn.subVectors(this.c,this.b),_i.subVectors(this.a,this.b),Gn.cross(_i).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return $n.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,n){return $n.getBarycoord(e,this.a,this.b,this.c,n)}getInterpolation(e,n,i,r,s){return $n.getInterpolation(e,this.a,this.b,this.c,n,i,r,s)}containsPoint(e){return $n.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return $n.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,n){const i=this.a,r=this.b,s=this.c;let a,o;is.subVectors(r,i),rs.subVectors(s,i),su.subVectors(e,i);const c=is.dot(su),l=rs.dot(su);if(c<=0&&l<=0)return n.copy(i);au.subVectors(e,r);const h=is.dot(au),f=rs.dot(au);if(h>=0&&f<=h)return n.copy(r);const u=c*f-h*l;if(u<=0&&c>=0&&h<=0)return a=c/(c-h),n.copy(i).addScaledVector(is,a);ou.subVectors(e,s);const p=is.dot(ou),m=rs.dot(ou);if(m>=0&&p<=m)return n.copy(s);const y=p*l-c*m;if(y<=0&&l>=0&&m<=0)return o=l/(l-m),n.copy(i).addScaledVector(rs,o);const x=h*m-p*f;if(x<=0&&f-h>=0&&p-m>=0)return fm.subVectors(s,r),o=(f-h)/(f-h+(p-m)),n.copy(r).addScaledVector(fm,o);const d=1/(x+y+u);return a=y*d,o=u*d,n.copy(i).addScaledVector(is,a).addScaledVector(rs,o)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}}class so{constructor(e=new z(1/0,1/0,1/0),n=new z(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=n}set(e,n){return this.min.copy(e),this.max.copy(n),this}setFromArray(e){this.makeEmpty();for(let n=0,i=e.length;n<i;n+=3)this.expandByPoint(Hn.fromArray(e,n));return this}setFromBufferAttribute(e){this.makeEmpty();for(let n=0,i=e.count;n<i;n++)this.expandByPoint(Hn.fromBufferAttribute(e,n));return this}setFromPoints(e){this.makeEmpty();for(let n=0,i=e.length;n<i;n++)this.expandByPoint(e[n]);return this}setFromCenterAndSize(e,n){const i=Hn.copy(n).multiplyScalar(.5);return this.min.copy(e).sub(i),this.max.copy(e).add(i),this}setFromObject(e,n=!1){return this.makeEmpty(),this.expandByObject(e,n)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,n=!1){e.updateWorldMatrix(!1,!1);const i=e.geometry;if(i!==void 0){const s=i.getAttribute("position");if(n===!0&&s!==void 0&&e.isInstancedMesh!==!0)for(let a=0,o=s.count;a<o;a++)e.isMesh===!0?e.getVertexPosition(a,Hn):Hn.fromBufferAttribute(s,a),Hn.applyMatrix4(e.matrixWorld),this.expandByPoint(Hn);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),Do.copy(e.boundingBox)):(i.boundingBox===null&&i.computeBoundingBox(),Do.copy(i.boundingBox)),Do.applyMatrix4(e.matrixWorld),this.union(Do)}const r=e.children;for(let s=0,a=r.length;s<a;s++)this.expandByObject(r[s],n);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,n){return n.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,Hn),Hn.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let n,i;return e.normal.x>0?(n=e.normal.x*this.min.x,i=e.normal.x*this.max.x):(n=e.normal.x*this.max.x,i=e.normal.x*this.min.x),e.normal.y>0?(n+=e.normal.y*this.min.y,i+=e.normal.y*this.max.y):(n+=e.normal.y*this.max.y,i+=e.normal.y*this.min.y),e.normal.z>0?(n+=e.normal.z*this.min.z,i+=e.normal.z*this.max.z):(n+=e.normal.z*this.max.z,i+=e.normal.z*this.min.z),n<=-e.constant&&i>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(ca),Io.subVectors(this.max,ca),ss.subVectors(e.a,ca),as.subVectors(e.b,ca),os.subVectors(e.c,ca),ji.subVectors(as,ss),Xi.subVectors(os,as),yr.subVectors(ss,os);let n=[0,-ji.z,ji.y,0,-Xi.z,Xi.y,0,-yr.z,yr.y,ji.z,0,-ji.x,Xi.z,0,-Xi.x,yr.z,0,-yr.x,-ji.y,ji.x,0,-Xi.y,Xi.x,0,-yr.y,yr.x,0];return!du(n,ss,as,os,Io)||(n=[1,0,0,0,1,0,0,0,1],!du(n,ss,as,os,Io))?!1:(Uo.crossVectors(ji,Xi),n=[Uo.x,Uo.y,Uo.z],du(n,ss,as,os,Io))}clampPoint(e,n){return n.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,Hn).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(Hn).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(Si[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),Si[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),Si[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),Si[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),Si[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),Si[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),Si[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),Si[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(Si),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(e){return this.min.fromArray(e.min),this.max.fromArray(e.max),this}}const Si=[new z,new z,new z,new z,new z,new z,new z,new z],Hn=new z,Do=new so,ss=new z,as=new z,os=new z,ji=new z,Xi=new z,yr=new z,ca=new z,Io=new z,Uo=new z,Sr=new z;function du(t,e,n,i,r){for(let s=0,a=t.length-3;s<=a;s+=3){Sr.fromArray(t,s);const o=r.x*Math.abs(Sr.x)+r.y*Math.abs(Sr.y)+r.z*Math.abs(Sr.z),c=e.dot(Sr),l=n.dot(Sr),h=i.dot(Sr);if(Math.max(-Math.max(c,l,h),Math.min(c,l,h))>o)return!1}return!0}const Dt=new z,Fo=new st;let s1=0;class wn extends qr{constructor(e,n,i=!1){if(super(),Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:s1++}),this.name="",this.array=e,this.itemSize=n,this.count=e!==void 0?e.length/n:0,this.normalized=i,this.usage=Zp,this.updateRanges=[],this.gpuType=ui,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,n){this.updateRanges.push({start:e,count:n})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,n,i){e*=this.itemSize,i*=n.itemSize;for(let r=0,s=this.itemSize;r<s;r++)this.array[e+r]=n.array[i+r];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let n=0,i=this.count;n<i;n++)Fo.fromBufferAttribute(this,n),Fo.applyMatrix3(e),this.setXY(n,Fo.x,Fo.y);else if(this.itemSize===3)for(let n=0,i=this.count;n<i;n++)Dt.fromBufferAttribute(this,n),Dt.applyMatrix3(e),this.setXYZ(n,Dt.x,Dt.y,Dt.z);return this}applyMatrix4(e){for(let n=0,i=this.count;n<i;n++)Dt.fromBufferAttribute(this,n),Dt.applyMatrix4(e),this.setXYZ(n,Dt.x,Dt.y,Dt.z);return this}applyNormalMatrix(e){for(let n=0,i=this.count;n<i;n++)Dt.fromBufferAttribute(this,n),Dt.applyNormalMatrix(e),this.setXYZ(n,Dt.x,Dt.y,Dt.z);return this}transformDirection(e){for(let n=0,i=this.count;n<i;n++)Dt.fromBufferAttribute(this,n),Dt.transformDirection(e),this.setXYZ(n,Dt.x,Dt.y,Dt.z);return this}set(e,n=0){return this.array.set(e,n),this}getComponent(e,n){let i=this.array[e*this.itemSize+n];return this.normalized&&(i=fs(i,this.array)),i}setComponent(e,n,i){return this.normalized&&(i=tn(i,this.array)),this.array[e*this.itemSize+n]=i,this}getX(e){let n=this.array[e*this.itemSize];return this.normalized&&(n=fs(n,this.array)),n}setX(e,n){return this.normalized&&(n=tn(n,this.array)),this.array[e*this.itemSize]=n,this}getY(e){let n=this.array[e*this.itemSize+1];return this.normalized&&(n=fs(n,this.array)),n}setY(e,n){return this.normalized&&(n=tn(n,this.array)),this.array[e*this.itemSize+1]=n,this}getZ(e){let n=this.array[e*this.itemSize+2];return this.normalized&&(n=fs(n,this.array)),n}setZ(e,n){return this.normalized&&(n=tn(n,this.array)),this.array[e*this.itemSize+2]=n,this}getW(e){let n=this.array[e*this.itemSize+3];return this.normalized&&(n=fs(n,this.array)),n}setW(e,n){return this.normalized&&(n=tn(n,this.array)),this.array[e*this.itemSize+3]=n,this}setXY(e,n,i){return e*=this.itemSize,this.normalized&&(n=tn(n,this.array),i=tn(i,this.array)),this.array[e+0]=n,this.array[e+1]=i,this}setXYZ(e,n,i,r){return e*=this.itemSize,this.normalized&&(n=tn(n,this.array),i=tn(i,this.array),r=tn(r,this.array)),this.array[e+0]=n,this.array[e+1]=i,this.array[e+2]=r,this}setXYZW(e,n,i,r,s){return e*=this.itemSize,this.normalized&&(n=tn(n,this.array),i=tn(i,this.array),r=tn(r,this.array),s=tn(s,this.array)),this.array[e+0]=n,this.array[e+1]=i,this.array[e+2]=r,this.array[e+3]=s,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==Zp&&(e.usage=this.usage),e}dispose(){this.dispatchEvent({type:"dispose"})}}class Ox extends wn{constructor(e,n,i){super(new Uint16Array(e),n,i)}}class Bx extends wn{constructor(e,n,i){super(new Uint32Array(e),n,i)}}class Gt extends wn{constructor(e,n,i){super(new Float32Array(e),n,i)}}const a1=new so,ua=new z,fu=new z;class mc{constructor(e=new z,n=-1){this.isSphere=!0,this.center=e,this.radius=n}set(e,n){return this.center.copy(e),this.radius=n,this}setFromPoints(e,n){const i=this.center;n!==void 0?i.copy(n):a1.setFromPoints(e).getCenter(i);let r=0;for(let s=0,a=e.length;s<a;s++)r=Math.max(r,i.distanceToSquared(e[s]));return this.radius=Math.sqrt(r),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){const n=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=n*n}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,n){const i=this.center.distanceToSquared(e);return n.copy(e),i>this.radius*this.radius&&(n.sub(this.center).normalize(),n.multiplyScalar(this.radius).add(this.center)),n}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;ua.subVectors(e,this.center);const n=ua.lengthSq();if(n>this.radius*this.radius){const i=Math.sqrt(n),r=(i-this.radius)*.5;this.center.addScaledVector(ua,r/i),this.radius+=r}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(fu.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(ua.copy(e.center).add(fu)),this.expandByPoint(ua.copy(e.center).sub(fu))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(e){return this.radius=e.radius,this.center.fromArray(e.center),this}}let o1=0;const Cn=new Lt,hu=new gn,ls=new z,_n=new so,da=new so,Bt=new z;class on extends qr{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:o1++}),this.uuid=Zs(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.indirectOffset=0,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={},this._transformed=!1}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(TS(e)?Bx:Ox)(e,1):this.index=e,this}setIndirect(e,n=0){return this.indirect=e,this.indirectOffset=n,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,n){return this.attributes[e]=n,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,n,i=0){this.groups.push({start:e,count:n,materialIndex:i})}clearGroups(){this.groups=[]}setDrawRange(e,n){this.drawRange.start=e,this.drawRange.count=n}applyMatrix4(e){const n=this.attributes.position;n!==void 0&&(n.applyMatrix4(e),n.needsUpdate=!0);const i=this.attributes.normal;if(i!==void 0){const s=new Ye().getNormalMatrix(e);i.applyNormalMatrix(s),i.needsUpdate=!0}const r=this.attributes.tangent;return r!==void 0&&(r.transformDirection(e),r.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this._transformed=!0,this}applyQuaternion(e){return Cn.makeRotationFromQuaternion(e),this.applyMatrix4(Cn),this}rotateX(e){return Cn.makeRotationX(e),this.applyMatrix4(Cn),this}rotateY(e){return Cn.makeRotationY(e),this.applyMatrix4(Cn),this}rotateZ(e){return Cn.makeRotationZ(e),this.applyMatrix4(Cn),this}translate(e,n,i){return Cn.makeTranslation(e,n,i),this.applyMatrix4(Cn),this}scale(e,n,i){return Cn.makeScale(e,n,i),this.applyMatrix4(Cn),this}lookAt(e){return hu.lookAt(e),hu.updateMatrix(),this.applyMatrix4(hu.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(ls).negate(),this.translate(ls.x,ls.y,ls.z),this}setFromPoints(e){const n=this.getAttribute("position");if(n===void 0){const i=[];for(let r=0,s=e.length;r<s;r++){const a=e[r];i.push(a.x,a.y,a.z||0)}this.setAttribute("position",new Gt(i,3))}else{const i=Math.min(e.length,n.count);for(let r=0;r<i;r++){const s=e[r];n.setXYZ(r,s.x,s.y,s.z||0)}e.length>n.count&&We("BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),n.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new so);const e=this.attributes.position,n=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){lt("BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new z(-1/0,-1/0,-1/0),new z(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),n)for(let i=0,r=n.length;i<r;i++){const s=n[i];_n.setFromBufferAttribute(s),this.morphTargetsRelative?(Bt.addVectors(this.boundingBox.min,_n.min),this.boundingBox.expandByPoint(Bt),Bt.addVectors(this.boundingBox.max,_n.max),this.boundingBox.expandByPoint(Bt)):(this.boundingBox.expandByPoint(_n.min),this.boundingBox.expandByPoint(_n.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&lt('BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new mc);const e=this.attributes.position,n=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){lt("BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new z,1/0);return}if(e){const i=this.boundingSphere.center;if(_n.setFromBufferAttribute(e),n)for(let s=0,a=n.length;s<a;s++){const o=n[s];da.setFromBufferAttribute(o),this.morphTargetsRelative?(Bt.addVectors(_n.min,da.min),_n.expandByPoint(Bt),Bt.addVectors(_n.max,da.max),_n.expandByPoint(Bt)):(_n.expandByPoint(da.min),_n.expandByPoint(da.max))}_n.getCenter(i);let r=0;for(let s=0,a=e.count;s<a;s++)Bt.fromBufferAttribute(e,s),r=Math.max(r,i.distanceToSquared(Bt));if(n)for(let s=0,a=n.length;s<a;s++){const o=n[s],c=this.morphTargetsRelative;for(let l=0,h=o.count;l<h;l++)Bt.fromBufferAttribute(o,l),c&&(ls.fromBufferAttribute(e,l),Bt.add(ls)),r=Math.max(r,i.distanceToSquared(Bt))}this.boundingSphere.radius=Math.sqrt(r),isNaN(this.boundingSphere.radius)&&lt('BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const e=this.index,n=this.attributes;if(e===null||n.position===void 0||n.normal===void 0||n.uv===void 0){lt("BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const i=n.position,r=n.normal,s=n.uv;let a=this.getAttribute("tangent");(a===void 0||a.count!==i.count)&&(a=new wn(new Float32Array(4*i.count),4),this.setAttribute("tangent",a));const o=[],c=[];for(let _=0;_<i.count;_++)o[_]=new z,c[_]=new z;const l=new z,h=new z,f=new z,u=new st,p=new st,m=new st,y=new z,x=new z;function d(_,R,P){l.fromBufferAttribute(i,_),h.fromBufferAttribute(i,R),f.fromBufferAttribute(i,P),u.fromBufferAttribute(s,_),p.fromBufferAttribute(s,R),m.fromBufferAttribute(s,P),h.sub(l),f.sub(l),p.sub(u),m.sub(u);const A=1/(p.x*m.y-m.x*p.y);isFinite(A)&&(y.copy(h).multiplyScalar(m.y).addScaledVector(f,-p.y).multiplyScalar(A),x.copy(f).multiplyScalar(p.x).addScaledVector(h,-m.x).multiplyScalar(A),o[_].add(y),o[R].add(y),o[P].add(y),c[_].add(x),c[R].add(x),c[P].add(x))}let v=this.groups;v.length===0&&(v=[{start:0,count:e.count}]);for(let _=0,R=v.length;_<R;++_){const P=v[_],A=P.start,L=P.count;for(let G=A,j=A+L;G<j;G+=3)d(e.getX(G+0),e.getX(G+1),e.getX(G+2))}const w=new z,M=new z,E=new z,T=new z;function C(_){E.fromBufferAttribute(r,_),T.copy(E);const R=o[_];w.copy(R),w.sub(E.multiplyScalar(E.dot(R))).normalize(),M.crossVectors(T,R);const A=M.dot(c[_])<0?-1:1;a.setXYZW(_,w.x,w.y,w.z,A)}for(let _=0,R=v.length;_<R;++_){const P=v[_],A=P.start,L=P.count;for(let G=A,j=A+L;G<j;G+=3)C(e.getX(G+0)),C(e.getX(G+1)),C(e.getX(G+2))}this._transformed=!0}computeVertexNormals(){const e=this.index,n=this.getAttribute("position");if(n!==void 0){let i=this.getAttribute("normal");if(i===void 0||i.count!==n.count)i=new wn(new Float32Array(n.count*3),3),this.setAttribute("normal",i);else for(let u=0,p=i.count;u<p;u++)i.setXYZ(u,0,0,0);const r=new z,s=new z,a=new z,o=new z,c=new z,l=new z,h=new z,f=new z;if(e)for(let u=0,p=e.count;u<p;u+=3){const m=e.getX(u+0),y=e.getX(u+1),x=e.getX(u+2);r.fromBufferAttribute(n,m),s.fromBufferAttribute(n,y),a.fromBufferAttribute(n,x),h.subVectors(a,s),f.subVectors(r,s),h.cross(f),o.fromBufferAttribute(i,m),c.fromBufferAttribute(i,y),l.fromBufferAttribute(i,x),o.add(h),c.add(h),l.add(h),i.setXYZ(m,o.x,o.y,o.z),i.setXYZ(y,c.x,c.y,c.z),i.setXYZ(x,l.x,l.y,l.z)}else for(let u=0,p=n.count;u<p;u+=3)r.fromBufferAttribute(n,u+0),s.fromBufferAttribute(n,u+1),a.fromBufferAttribute(n,u+2),h.subVectors(a,s),f.subVectors(r,s),h.cross(f),i.setXYZ(u+0,h.x,h.y,h.z),i.setXYZ(u+1,h.x,h.y,h.z),i.setXYZ(u+2,h.x,h.y,h.z);this.normalizeNormals(),i.needsUpdate=!0}}normalizeNormals(){const e=this.attributes.normal;for(let n=0,i=e.count;n<i;n++)Bt.fromBufferAttribute(e,n),Bt.normalize(),e.setXYZ(n,Bt.x,Bt.y,Bt.z)}toNonIndexed(){function e(o,c){const l=o.array,h=o.itemSize,f=o.normalized,u=new l.constructor(c.length*h);let p=0,m=0;for(let y=0,x=c.length;y<x;y++){o.isInterleavedBufferAttribute?p=c[y]*o.data.stride+o.offset:p=c[y]*h;for(let d=0;d<h;d++)u[m++]=l[p++]}return new wn(u,h,f)}if(this.index===null)return We("BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const n=new on,i=this.index.array,r=this.attributes;for(const o in r){const c=r[o],l=e(c,i);n.setAttribute(o,l)}const s=this.morphAttributes;for(const o in s){const c=[],l=s[o];for(let h=0,f=l.length;h<f;h++){const u=l[h],p=e(u,i);c.push(p)}n.morphAttributes[o]=c}n.morphTargetsRelative=this.morphTargetsRelative;const a=this.groups;for(let o=0,c=a.length;o<c;o++){const l=a[o];n.addGroup(l.start,l.count,l.materialIndex)}return n}toJSON(){const e={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.parameters!==void 0&&this._transformed===!0?"BufferGeometry":this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0&&this._transformed!==!0){const c=this.parameters;for(const l in c)c[l]!==void 0&&(e[l]=c[l]);return e}e.data={attributes:{}};const n=this.index;n!==null&&(e.data.index={type:n.array.constructor.name,array:Array.prototype.slice.call(n.array)});const i=this.attributes;for(const c in i){const l=i[c];e.data.attributes[c]=l.toJSON(e.data)}const r={};let s=!1;for(const c in this.morphAttributes){const l=this.morphAttributes[c],h=[];for(let f=0,u=l.length;f<u;f++){const p=l[f];h.push(p.toJSON(e.data))}h.length>0&&(r[c]=h,s=!0)}s&&(e.data.morphAttributes=r,e.data.morphTargetsRelative=this.morphTargetsRelative);const a=this.groups;a.length>0&&(e.data.groups=JSON.parse(JSON.stringify(a)));const o=this.boundingSphere;return o!==null&&(e.data.boundingSphere=o.toJSON()),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const n={};this.name=e.name;const i=e.index;i!==null&&this.setIndex(i.clone());const r=e.attributes;for(const l in r){const h=r[l];this.setAttribute(l,h.clone(n))}const s=e.morphAttributes;for(const l in s){const h=[],f=s[l];for(let u=0,p=f.length;u<p;u++)h.push(f[u].clone(n));this.morphAttributes[l]=h}this.morphTargetsRelative=e.morphTargetsRelative;const a=e.groups;for(let l=0,h=a.length;l<h;l++){const f=a[l];this.addGroup(f.start,f.count,f.materialIndex)}const o=e.boundingBox;o!==null&&(this.boundingBox=o.clone());const c=e.boundingSphere;return c!==null&&(this.boundingSphere=c.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this._transformed=e._transformed,this}dispose(){this.dispatchEvent({type:"dispose"})}}let l1=0;class ao extends qr{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:l1++}),this.uuid=Zs(),this.name="",this.type="Material",this.blending=Ls,this.side=pr,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=vd,this.blendDst=_d,this.blendEquation=Cr,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new tt(0,0,0),this.blendAlpha=0,this.depthFunc=Gs,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=Kp,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Qr,this.stencilZFail=Qr,this.stencilZPass=Qr,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(const n in e){const i=e[n];if(i===void 0){We(`Material: parameter '${n}' has value of undefined.`);continue}const r=this[n];if(r===void 0){We(`Material: '${n}' is not a property of THREE.${this.type}.`);continue}r&&r.isColor?r.set(i):r&&r.isVector2&&i&&i.isVector2||r&&r.isEuler&&i&&i.isEuler||r&&r.isVector3&&i&&i.isVector3?r.copy(i):this[n]=i}}toJSON(e){const n=e===void 0||typeof e=="string";n&&(e={textures:{},images:{}});const i={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};i.uuid=this.uuid,i.type=this.type,this.name!==""&&(i.name=this.name),this.color&&this.color.isColor&&(i.color=this.color.getHex()),this.roughness!==void 0&&(i.roughness=this.roughness),this.metalness!==void 0&&(i.metalness=this.metalness),this.sheen!==void 0&&(i.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(i.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(i.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(i.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(i.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(i.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(i.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(i.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(i.shininess=this.shininess),this.clearcoat!==void 0&&(i.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(i.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(i.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(i.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(i.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,i.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(i.sheenColorMap=this.sheenColorMap.toJSON(e).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(i.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(e).uuid),this.dispersion!==void 0&&(i.dispersion=this.dispersion),this.iridescence!==void 0&&(i.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(i.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(i.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(i.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(i.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(i.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(i.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(i.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(i.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(i.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(i.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(i.lightMap=this.lightMap.toJSON(e).uuid,i.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(i.aoMap=this.aoMap.toJSON(e).uuid,i.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(i.bumpMap=this.bumpMap.toJSON(e).uuid,i.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(i.normalMap=this.normalMap.toJSON(e).uuid,i.normalMapType=this.normalMapType,i.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(i.displacementMap=this.displacementMap.toJSON(e).uuid,i.displacementScale=this.displacementScale,i.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(i.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(i.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(i.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(i.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(i.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(i.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(i.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(i.combine=this.combine)),this.envMapRotation!==void 0&&(i.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(i.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(i.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(i.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(i.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(i.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(i.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(i.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(i.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(i.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(i.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(i.size=this.size),this.shadowSide!==null&&(i.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(i.sizeAttenuation=this.sizeAttenuation),this.blending!==Ls&&(i.blending=this.blending),this.side!==pr&&(i.side=this.side),this.vertexColors===!0&&(i.vertexColors=!0),this.opacity<1&&(i.opacity=this.opacity),this.transparent===!0&&(i.transparent=!0),this.blendSrc!==vd&&(i.blendSrc=this.blendSrc),this.blendDst!==_d&&(i.blendDst=this.blendDst),this.blendEquation!==Cr&&(i.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(i.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(i.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(i.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(i.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(i.blendAlpha=this.blendAlpha),this.depthFunc!==Gs&&(i.depthFunc=this.depthFunc),this.depthTest===!1&&(i.depthTest=this.depthTest),this.depthWrite===!1&&(i.depthWrite=this.depthWrite),this.colorWrite===!1&&(i.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(i.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==Kp&&(i.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(i.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(i.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==Qr&&(i.stencilFail=this.stencilFail),this.stencilZFail!==Qr&&(i.stencilZFail=this.stencilZFail),this.stencilZPass!==Qr&&(i.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(i.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(i.rotation=this.rotation),this.polygonOffset===!0&&(i.polygonOffset=!0),this.polygonOffsetFactor!==0&&(i.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(i.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(i.linewidth=this.linewidth),this.dashSize!==void 0&&(i.dashSize=this.dashSize),this.gapSize!==void 0&&(i.gapSize=this.gapSize),this.scale!==void 0&&(i.scale=this.scale),this.dithering===!0&&(i.dithering=!0),this.alphaTest>0&&(i.alphaTest=this.alphaTest),this.alphaHash===!0&&(i.alphaHash=!0),this.alphaToCoverage===!0&&(i.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(i.premultipliedAlpha=!0),this.forceSinglePass===!0&&(i.forceSinglePass=!0),this.allowOverride===!1&&(i.allowOverride=!1),this.wireframe===!0&&(i.wireframe=!0),this.wireframeLinewidth>1&&(i.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(i.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(i.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(i.flatShading=!0),this.visible===!1&&(i.visible=!1),this.toneMapped===!1&&(i.toneMapped=!1),this.fog===!1&&(i.fog=!1),Object.keys(this.userData).length>0&&(i.userData=this.userData);function r(s){const a=[];for(const o in s){const c=s[o];delete c.metadata,a.push(c)}return a}if(n){const s=r(e.textures),a=r(e.images);s.length>0&&(i.textures=s),a.length>0&&(i.images=a)}return i}fromJSON(e,n){if(e.uuid!==void 0&&(this.uuid=e.uuid),e.name!==void 0&&(this.name=e.name),e.color!==void 0&&this.color!==void 0&&this.color.setHex(e.color),e.roughness!==void 0&&(this.roughness=e.roughness),e.metalness!==void 0&&(this.metalness=e.metalness),e.sheen!==void 0&&(this.sheen=e.sheen),e.sheenColor!==void 0&&(this.sheenColor=new tt().setHex(e.sheenColor)),e.sheenRoughness!==void 0&&(this.sheenRoughness=e.sheenRoughness),e.emissive!==void 0&&this.emissive!==void 0&&this.emissive.setHex(e.emissive),e.specular!==void 0&&this.specular!==void 0&&this.specular.setHex(e.specular),e.specularIntensity!==void 0&&(this.specularIntensity=e.specularIntensity),e.specularColor!==void 0&&this.specularColor!==void 0&&this.specularColor.setHex(e.specularColor),e.shininess!==void 0&&(this.shininess=e.shininess),e.clearcoat!==void 0&&(this.clearcoat=e.clearcoat),e.clearcoatRoughness!==void 0&&(this.clearcoatRoughness=e.clearcoatRoughness),e.dispersion!==void 0&&(this.dispersion=e.dispersion),e.iridescence!==void 0&&(this.iridescence=e.iridescence),e.iridescenceIOR!==void 0&&(this.iridescenceIOR=e.iridescenceIOR),e.iridescenceThicknessRange!==void 0&&(this.iridescenceThicknessRange=e.iridescenceThicknessRange),e.transmission!==void 0&&(this.transmission=e.transmission),e.thickness!==void 0&&(this.thickness=e.thickness),e.attenuationDistance!==void 0&&(this.attenuationDistance=e.attenuationDistance),e.attenuationColor!==void 0&&this.attenuationColor!==void 0&&this.attenuationColor.setHex(e.attenuationColor),e.anisotropy!==void 0&&(this.anisotropy=e.anisotropy),e.anisotropyRotation!==void 0&&(this.anisotropyRotation=e.anisotropyRotation),e.fog!==void 0&&(this.fog=e.fog),e.flatShading!==void 0&&(this.flatShading=e.flatShading),e.blending!==void 0&&(this.blending=e.blending),e.combine!==void 0&&(this.combine=e.combine),e.side!==void 0&&(this.side=e.side),e.shadowSide!==void 0&&(this.shadowSide=e.shadowSide),e.opacity!==void 0&&(this.opacity=e.opacity),e.transparent!==void 0&&(this.transparent=e.transparent),e.alphaTest!==void 0&&(this.alphaTest=e.alphaTest),e.alphaHash!==void 0&&(this.alphaHash=e.alphaHash),e.depthFunc!==void 0&&(this.depthFunc=e.depthFunc),e.depthTest!==void 0&&(this.depthTest=e.depthTest),e.depthWrite!==void 0&&(this.depthWrite=e.depthWrite),e.colorWrite!==void 0&&(this.colorWrite=e.colorWrite),e.blendSrc!==void 0&&(this.blendSrc=e.blendSrc),e.blendDst!==void 0&&(this.blendDst=e.blendDst),e.blendEquation!==void 0&&(this.blendEquation=e.blendEquation),e.blendSrcAlpha!==void 0&&(this.blendSrcAlpha=e.blendSrcAlpha),e.blendDstAlpha!==void 0&&(this.blendDstAlpha=e.blendDstAlpha),e.blendEquationAlpha!==void 0&&(this.blendEquationAlpha=e.blendEquationAlpha),e.blendColor!==void 0&&this.blendColor!==void 0&&this.blendColor.setHex(e.blendColor),e.blendAlpha!==void 0&&(this.blendAlpha=e.blendAlpha),e.stencilWriteMask!==void 0&&(this.stencilWriteMask=e.stencilWriteMask),e.stencilFunc!==void 0&&(this.stencilFunc=e.stencilFunc),e.stencilRef!==void 0&&(this.stencilRef=e.stencilRef),e.stencilFuncMask!==void 0&&(this.stencilFuncMask=e.stencilFuncMask),e.stencilFail!==void 0&&(this.stencilFail=e.stencilFail),e.stencilZFail!==void 0&&(this.stencilZFail=e.stencilZFail),e.stencilZPass!==void 0&&(this.stencilZPass=e.stencilZPass),e.stencilWrite!==void 0&&(this.stencilWrite=e.stencilWrite),e.wireframe!==void 0&&(this.wireframe=e.wireframe),e.wireframeLinewidth!==void 0&&(this.wireframeLinewidth=e.wireframeLinewidth),e.wireframeLinecap!==void 0&&(this.wireframeLinecap=e.wireframeLinecap),e.wireframeLinejoin!==void 0&&(this.wireframeLinejoin=e.wireframeLinejoin),e.rotation!==void 0&&(this.rotation=e.rotation),e.linewidth!==void 0&&(this.linewidth=e.linewidth),e.dashSize!==void 0&&(this.dashSize=e.dashSize),e.gapSize!==void 0&&(this.gapSize=e.gapSize),e.scale!==void 0&&(this.scale=e.scale),e.polygonOffset!==void 0&&(this.polygonOffset=e.polygonOffset),e.polygonOffsetFactor!==void 0&&(this.polygonOffsetFactor=e.polygonOffsetFactor),e.polygonOffsetUnits!==void 0&&(this.polygonOffsetUnits=e.polygonOffsetUnits),e.dithering!==void 0&&(this.dithering=e.dithering),e.alphaToCoverage!==void 0&&(this.alphaToCoverage=e.alphaToCoverage),e.premultipliedAlpha!==void 0&&(this.premultipliedAlpha=e.premultipliedAlpha),e.forceSinglePass!==void 0&&(this.forceSinglePass=e.forceSinglePass),e.allowOverride!==void 0&&(this.allowOverride=e.allowOverride),e.visible!==void 0&&(this.visible=e.visible),e.toneMapped!==void 0&&(this.toneMapped=e.toneMapped),e.userData!==void 0&&(this.userData=e.userData),e.vertexColors!==void 0&&(typeof e.vertexColors=="number"?this.vertexColors=e.vertexColors>0:this.vertexColors=e.vertexColors),e.size!==void 0&&(this.size=e.size),e.sizeAttenuation!==void 0&&(this.sizeAttenuation=e.sizeAttenuation),e.map!==void 0&&(this.map=n[e.map]||null),e.matcap!==void 0&&(this.matcap=n[e.matcap]||null),e.alphaMap!==void 0&&(this.alphaMap=n[e.alphaMap]||null),e.bumpMap!==void 0&&(this.bumpMap=n[e.bumpMap]||null),e.bumpScale!==void 0&&(this.bumpScale=e.bumpScale),e.normalMap!==void 0&&(this.normalMap=n[e.normalMap]||null),e.normalMapType!==void 0&&(this.normalMapType=e.normalMapType),e.normalScale!==void 0){let i=e.normalScale;Array.isArray(i)===!1&&(i=[i,i]),this.normalScale=new st().fromArray(i)}return e.displacementMap!==void 0&&(this.displacementMap=n[e.displacementMap]||null),e.displacementScale!==void 0&&(this.displacementScale=e.displacementScale),e.displacementBias!==void 0&&(this.displacementBias=e.displacementBias),e.roughnessMap!==void 0&&(this.roughnessMap=n[e.roughnessMap]||null),e.metalnessMap!==void 0&&(this.metalnessMap=n[e.metalnessMap]||null),e.emissiveMap!==void 0&&(this.emissiveMap=n[e.emissiveMap]||null),e.emissiveIntensity!==void 0&&(this.emissiveIntensity=e.emissiveIntensity),e.specularMap!==void 0&&(this.specularMap=n[e.specularMap]||null),e.specularIntensityMap!==void 0&&(this.specularIntensityMap=n[e.specularIntensityMap]||null),e.specularColorMap!==void 0&&(this.specularColorMap=n[e.specularColorMap]||null),e.envMap!==void 0&&(this.envMap=n[e.envMap]||null),e.envMapRotation!==void 0&&this.envMapRotation.fromArray(e.envMapRotation),e.envMapIntensity!==void 0&&(this.envMapIntensity=e.envMapIntensity),e.reflectivity!==void 0&&(this.reflectivity=e.reflectivity),e.refractionRatio!==void 0&&(this.refractionRatio=e.refractionRatio),e.lightMap!==void 0&&(this.lightMap=n[e.lightMap]||null),e.lightMapIntensity!==void 0&&(this.lightMapIntensity=e.lightMapIntensity),e.aoMap!==void 0&&(this.aoMap=n[e.aoMap]||null),e.aoMapIntensity!==void 0&&(this.aoMapIntensity=e.aoMapIntensity),e.gradientMap!==void 0&&(this.gradientMap=n[e.gradientMap]||null),e.clearcoatMap!==void 0&&(this.clearcoatMap=n[e.clearcoatMap]||null),e.clearcoatRoughnessMap!==void 0&&(this.clearcoatRoughnessMap=n[e.clearcoatRoughnessMap]||null),e.clearcoatNormalMap!==void 0&&(this.clearcoatNormalMap=n[e.clearcoatNormalMap]||null),e.clearcoatNormalScale!==void 0&&(this.clearcoatNormalScale=new st().fromArray(e.clearcoatNormalScale)),e.iridescenceMap!==void 0&&(this.iridescenceMap=n[e.iridescenceMap]||null),e.iridescenceThicknessMap!==void 0&&(this.iridescenceThicknessMap=n[e.iridescenceThicknessMap]||null),e.transmissionMap!==void 0&&(this.transmissionMap=n[e.transmissionMap]||null),e.thicknessMap!==void 0&&(this.thicknessMap=n[e.thicknessMap]||null),e.anisotropyMap!==void 0&&(this.anisotropyMap=n[e.anisotropyMap]||null),e.sheenColorMap!==void 0&&(this.sheenColorMap=n[e.sheenColorMap]||null),e.sheenRoughnessMap!==void 0&&(this.sheenRoughnessMap=n[e.sheenRoughnessMap]||null),this}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;const n=e.clippingPlanes;let i=null;if(n!==null){const r=n.length;i=new Array(r);for(let s=0;s!==r;++s)i[s]=n[s].clone()}return this.clippingPlanes=i,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.allowOverride=e.allowOverride,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}}const Mi=new z,pu=new z,ko=new z,$i=new z,mu=new z,Oo=new z,gu=new z;class zx{constructor(e=new z,n=new z(0,0,-1)){this.origin=e,this.direction=n}set(e,n){return this.origin.copy(e),this.direction.copy(n),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,n){return n.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,Mi)),this}closestPointToPoint(e,n){n.subVectors(e,this.origin);const i=n.dot(this.direction);return i<0?n.copy(this.origin):n.copy(this.origin).addScaledVector(this.direction,i)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){const n=Mi.subVectors(e,this.origin).dot(this.direction);return n<0?this.origin.distanceToSquared(e):(Mi.copy(this.origin).addScaledVector(this.direction,n),Mi.distanceToSquared(e))}distanceSqToSegment(e,n,i,r){pu.copy(e).add(n).multiplyScalar(.5),ko.copy(n).sub(e).normalize(),$i.copy(this.origin).sub(pu);const s=e.distanceTo(n)*.5,a=-this.direction.dot(ko),o=$i.dot(this.direction),c=-$i.dot(ko),l=$i.lengthSq(),h=Math.abs(1-a*a);let f,u,p,m;if(h>0)if(f=a*c-o,u=a*o-c,m=s*h,f>=0)if(u>=-m)if(u<=m){const y=1/h;f*=y,u*=y,p=f*(f+a*u+2*o)+u*(a*f+u+2*c)+l}else u=s,f=Math.max(0,-(a*u+o)),p=-f*f+u*(u+2*c)+l;else u=-s,f=Math.max(0,-(a*u+o)),p=-f*f+u*(u+2*c)+l;else u<=-m?(f=Math.max(0,-(-a*s+o)),u=f>0?-s:Math.min(Math.max(-s,-c),s),p=-f*f+u*(u+2*c)+l):u<=m?(f=0,u=Math.min(Math.max(-s,-c),s),p=u*(u+2*c)+l):(f=Math.max(0,-(a*s+o)),u=f>0?s:Math.min(Math.max(-s,-c),s),p=-f*f+u*(u+2*c)+l);else u=a>0?-s:s,f=Math.max(0,-(a*u+o)),p=-f*f+u*(u+2*c)+l;return i&&i.copy(this.origin).addScaledVector(this.direction,f),r&&r.copy(pu).addScaledVector(ko,u),p}intersectSphere(e,n){Mi.subVectors(e.center,this.origin);const i=Mi.dot(this.direction),r=Mi.dot(Mi)-i*i,s=e.radius*e.radius;if(r>s)return null;const a=Math.sqrt(s-r),o=i-a,c=i+a;return c<0?null:o<0?this.at(c,n):this.at(o,n)}intersectsSphere(e){return e.radius<0?!1:this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){const n=e.normal.dot(this.direction);if(n===0)return e.distanceToPoint(this.origin)===0?0:null;const i=-(this.origin.dot(e.normal)+e.constant)/n;return i>=0?i:null}intersectPlane(e,n){const i=this.distanceToPlane(e);return i===null?null:this.at(i,n)}intersectsPlane(e){const n=e.distanceToPoint(this.origin);return n===0||e.normal.dot(this.direction)*n<0}intersectBox(e,n){let i,r,s,a,o,c;const l=1/this.direction.x,h=1/this.direction.y,f=1/this.direction.z,u=this.origin;return l>=0?(i=(e.min.x-u.x)*l,r=(e.max.x-u.x)*l):(i=(e.max.x-u.x)*l,r=(e.min.x-u.x)*l),h>=0?(s=(e.min.y-u.y)*h,a=(e.max.y-u.y)*h):(s=(e.max.y-u.y)*h,a=(e.min.y-u.y)*h),i>a||s>r||((s>i||isNaN(i))&&(i=s),(a<r||isNaN(r))&&(r=a),f>=0?(o=(e.min.z-u.z)*f,c=(e.max.z-u.z)*f):(o=(e.max.z-u.z)*f,c=(e.min.z-u.z)*f),i>c||o>r)||((o>i||i!==i)&&(i=o),(c<r||r!==r)&&(r=c),r<0)?null:this.at(i>=0?i:r,n)}intersectsBox(e){return this.intersectBox(e,Mi)!==null}intersectTriangle(e,n,i,r,s){mu.subVectors(n,e),Oo.subVectors(i,e),gu.crossVectors(mu,Oo);let a=this.direction.dot(gu),o;if(a>0){if(r)return null;o=1}else if(a<0)o=-1,a=-a;else return null;$i.subVectors(this.origin,e);const c=o*this.direction.dot(Oo.crossVectors($i,Oo));if(c<0)return null;const l=o*this.direction.dot(mu.cross($i));if(l<0||c+l>a)return null;const h=-o*$i.dot(gu);return h<0?null:this.at(h/a,s)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class La extends ao{constructor(e){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new tt(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new Wr,this.combine=vx,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}}const hm=new Lt,Mr=new zx,Bo=new mc,pm=new z,zo=new z,Vo=new z,Go=new z,xu=new z,Ho=new z,mm=new z,Wo=new z;class kn extends gn{constructor(e=new on,n=new La){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=n,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(e,n){return super.copy(e,n),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){const n=this.geometry.morphAttributes,i=Object.keys(n);if(i.length>0){const r=n[i[0]];if(r!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,a=r.length;s<a;s++){const o=r[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=s}}}}getVertexPosition(e,n){const i=this.geometry,r=i.attributes.position,s=i.morphAttributes.position,a=i.morphTargetsRelative;n.fromBufferAttribute(r,e);const o=this.morphTargetInfluences;if(s&&o){Ho.set(0,0,0);for(let c=0,l=s.length;c<l;c++){const h=o[c],f=s[c];h!==0&&(xu.fromBufferAttribute(f,e),a?Ho.addScaledVector(xu,h):Ho.addScaledVector(xu.sub(n),h))}n.add(Ho)}return n}raycast(e,n){const i=this.geometry,r=this.material,s=this.matrixWorld;r!==void 0&&(i.boundingSphere===null&&i.computeBoundingSphere(),Bo.copy(i.boundingSphere),Bo.applyMatrix4(s),Mr.copy(e.ray).recast(e.near),!(Bo.containsPoint(Mr.origin)===!1&&(Mr.intersectSphere(Bo,pm)===null||Mr.origin.distanceToSquared(pm)>(e.far-e.near)**2))&&(hm.copy(s).invert(),Mr.copy(e.ray).applyMatrix4(hm),!(i.boundingBox!==null&&Mr.intersectsBox(i.boundingBox)===!1)&&this._computeIntersections(e,n,Mr)))}_computeIntersections(e,n,i){let r;const s=this.geometry,a=this.material,o=s.index,c=s.attributes.position,l=s.attributes.uv,h=s.attributes.uv1,f=s.attributes.normal,u=s.groups,p=s.drawRange;if(o!==null)if(Array.isArray(a))for(let m=0,y=u.length;m<y;m++){const x=u[m],d=a[x.materialIndex],v=Math.max(x.start,p.start),w=Math.min(o.count,Math.min(x.start+x.count,p.start+p.count));for(let M=v,E=w;M<E;M+=3){const T=o.getX(M),C=o.getX(M+1),_=o.getX(M+2);r=jo(this,d,e,i,l,h,f,T,C,_),r&&(r.faceIndex=Math.floor(M/3),r.face.materialIndex=x.materialIndex,n.push(r))}}else{const m=Math.max(0,p.start),y=Math.min(o.count,p.start+p.count);for(let x=m,d=y;x<d;x+=3){const v=o.getX(x),w=o.getX(x+1),M=o.getX(x+2);r=jo(this,a,e,i,l,h,f,v,w,M),r&&(r.faceIndex=Math.floor(x/3),n.push(r))}}else if(c!==void 0)if(Array.isArray(a))for(let m=0,y=u.length;m<y;m++){const x=u[m],d=a[x.materialIndex],v=Math.max(x.start,p.start),w=Math.min(c.count,Math.min(x.start+x.count,p.start+p.count));for(let M=v,E=w;M<E;M+=3){const T=M,C=M+1,_=M+2;r=jo(this,d,e,i,l,h,f,T,C,_),r&&(r.faceIndex=Math.floor(M/3),r.face.materialIndex=x.materialIndex,n.push(r))}}else{const m=Math.max(0,p.start),y=Math.min(c.count,p.start+p.count);for(let x=m,d=y;x<d;x+=3){const v=x,w=x+1,M=x+2;r=jo(this,a,e,i,l,h,f,v,w,M),r&&(r.faceIndex=Math.floor(x/3),n.push(r))}}}}function c1(t,e,n,i,r,s,a,o){let c;if(e.side===mn?c=i.intersectTriangle(a,s,r,!0,o):c=i.intersectTriangle(r,s,a,e.side===pr,o),c===null)return null;Wo.copy(o),Wo.applyMatrix4(t.matrixWorld);const l=n.ray.origin.distanceTo(Wo);return l<n.near||l>n.far?null:{distance:l,point:Wo.clone(),object:t}}function jo(t,e,n,i,r,s,a,o,c,l){t.getVertexPosition(o,zo),t.getVertexPosition(c,Vo),t.getVertexPosition(l,Go);const h=c1(t,e,n,i,zo,Vo,Go,mm);if(h){const f=new z;$n.getBarycoord(mm,zo,Vo,Go,f),r&&(h.uv=$n.getInterpolatedAttribute(r,o,c,l,f,new st)),s&&(h.uv1=$n.getInterpolatedAttribute(s,o,c,l,f,new st)),a&&(h.normal=$n.getInterpolatedAttribute(a,o,c,l,f,new z),h.normal.dot(i.direction)>0&&h.normal.multiplyScalar(-1));const u={a:o,b:c,c:l,normal:new z,materialIndex:0};$n.getNormal(zo,Vo,Go,u.normal),h.face=u,h.barycoord=f}return h}class u1 extends an{constructor(e=null,n=1,i=1,r,s,a,o,c,l=Wt,h=Wt,f,u){super(null,a,o,c,l,h,r,s,f,u),this.isDataTexture=!0,this.image={data:e,width:n,height:i},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}const vu=new z,d1=new z,f1=new Ye;class br{constructor(e=new z(1,0,0),n=0){this.isPlane=!0,this.normal=e,this.constant=n}set(e,n){return this.normal.copy(e),this.constant=n,this}setComponents(e,n,i,r){return this.normal.set(e,n,i),this.constant=r,this}setFromNormalAndCoplanarPoint(e,n){return this.normal.copy(e),this.constant=-n.dot(this.normal),this}setFromCoplanarPoints(e,n,i){const r=vu.subVectors(i,n).cross(d1.subVectors(e,n)).normalize();return this.setFromNormalAndCoplanarPoint(r,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){const e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,n){return n.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,n,i=!0){const r=e.delta(vu),s=this.normal.dot(r);if(s===0)return this.distanceToPoint(e.start)===0?n.copy(e.start):null;const a=-(e.start.dot(this.normal)+this.constant)/s;return i===!0&&(a<0||a>1)?null:n.copy(e.start).addScaledVector(r,a)}intersectsLine(e){const n=this.distanceToPoint(e.start),i=this.distanceToPoint(e.end);return n<0&&i>0||i<0&&n>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,n){const i=n||f1.getNormalMatrix(e),r=this.coplanarPoint(vu).applyMatrix4(e),s=this.normal.applyMatrix3(i).normalize();return this.constant=-r.dot(s),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}}const wr=new mc,h1=new st(.5,.5),Xo=new z;class Vx{constructor(e=new br,n=new br,i=new br,r=new br,s=new br,a=new br){this.planes=[e,n,i,r,s,a]}set(e,n,i,r,s,a){const o=this.planes;return o[0].copy(e),o[1].copy(n),o[2].copy(i),o[3].copy(r),o[4].copy(s),o[5].copy(a),this}copy(e){const n=this.planes;for(let i=0;i<6;i++)n[i].copy(e.planes[i]);return this}setFromProjectionMatrix(e,n=di,i=!1){const r=this.planes,s=e.elements,a=s[0],o=s[1],c=s[2],l=s[3],h=s[4],f=s[5],u=s[6],p=s[7],m=s[8],y=s[9],x=s[10],d=s[11],v=s[12],w=s[13],M=s[14],E=s[15];if(r[0].setComponents(l-a,p-h,d-m,E-v).normalize(),r[1].setComponents(l+a,p+h,d+m,E+v).normalize(),r[2].setComponents(l+o,p+f,d+y,E+w).normalize(),r[3].setComponents(l-o,p-f,d-y,E-w).normalize(),i)r[4].setComponents(c,u,x,M).normalize(),r[5].setComponents(l-c,p-u,d-x,E-M).normalize();else if(r[4].setComponents(l-c,p-u,d-x,E-M).normalize(),n===di)r[5].setComponents(l+c,p+u,d+x,E+M).normalize();else if(n===$l)r[5].setComponents(c,u,x,M).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+n);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),wr.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{const n=e.geometry;n.boundingSphere===null&&n.computeBoundingSphere(),wr.copy(n.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(wr)}intersectsSprite(e){wr.center.set(0,0,0);const n=h1.distanceTo(e.center);return wr.radius=.7071067811865476+n,wr.applyMatrix4(e.matrixWorld),this.intersectsSphere(wr)}intersectsSphere(e){const n=this.planes,i=e.center,r=-e.radius;for(let s=0;s<6;s++)if(n[s].distanceToPoint(i)<r)return!1;return!0}intersectsBox(e){const n=this.planes;for(let i=0;i<6;i++){const r=n[i];if(Xo.x=r.normal.x>0?e.max.x:e.min.x,Xo.y=r.normal.y>0?e.max.y:e.min.y,Xo.z=r.normal.z>0?e.max.z:e.min.z,r.distanceToPoint(Xo)<0)return!1}return!0}containsPoint(e){const n=this.planes;for(let i=0;i<6;i++)if(n[i].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}class af extends ao{constructor(e){super(),this.isPointsMaterial=!0,this.type="PointsMaterial",this.color=new tt(16777215),this.map=null,this.alphaMap=null,this.size=1,this.sizeAttenuation=!0,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.alphaMap=e.alphaMap,this.size=e.size,this.sizeAttenuation=e.sizeAttenuation,this.fog=e.fog,this}}const gm=new Lt,of=new zx,$o=new mc,qo=new z;class xm extends gn{constructor(e=new on,n=new af){super(),this.isPoints=!0,this.type="Points",this.geometry=e,this.material=n,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(e,n){return super.copy(e,n),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}raycast(e,n){const i=this.geometry,r=this.matrixWorld,s=e.params.Points.threshold,a=i.drawRange;if(i.boundingSphere===null&&i.computeBoundingSphere(),$o.copy(i.boundingSphere),$o.applyMatrix4(r),$o.radius+=s,e.ray.intersectsSphere($o)===!1)return;gm.copy(r).invert(),of.copy(e.ray).applyMatrix4(gm);const o=s/((this.scale.x+this.scale.y+this.scale.z)/3),c=o*o,l=i.index,f=i.attributes.position;if(l!==null){const u=Math.max(0,a.start),p=Math.min(l.count,a.start+a.count);for(let m=u,y=p;m<y;m++){const x=l.getX(m);qo.fromBufferAttribute(f,x),vm(qo,x,c,r,e,n,this)}}else{const u=Math.max(0,a.start),p=Math.min(f.count,a.start+a.count);for(let m=u,y=p;m<y;m++)qo.fromBufferAttribute(f,m),vm(qo,m,c,r,e,n,this)}}updateMorphTargets(){const n=this.geometry.morphAttributes,i=Object.keys(n);if(i.length>0){const r=n[i[0]];if(r!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,a=r.length;s<a;s++){const o=r[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=s}}}}}function vm(t,e,n,i,r,s,a){const o=of.distanceSqToPoint(t);if(o<n){const c=new z;of.closestPointToPoint(t,c),c.applyMatrix4(i);const l=r.ray.origin.distanceTo(c);if(l<r.near||l>r.far)return;s.push({distance:l,distanceToRay:Math.sqrt(o),point:c,index:e,face:null,faceIndex:null,barycoord:null,object:a})}}class Gx extends an{constructor(e=[],n=Gr,i,r,s,a,o,c,l,h){super(e,n,i,r,s,a,o,c,l,h),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}}class Ws extends an{constructor(e,n,i=gi,r,s,a,o=Wt,c=Wt,l,h=Fi,f=1){if(h!==Fi&&h!==Ir)throw new Error("THREE.DepthTexture: format must be either THREE.DepthFormat or THREE.DepthStencilFormat");const u={width:e,height:n,depth:f};super(u,r,s,a,o,c,h,i,l),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.source=new xh(Object.assign({},e.image)),this.compareFunction=e.compareFunction,this}toJSON(e){const n=super.toJSON(e);return this.compareFunction!==null&&(n.compareFunction=this.compareFunction),n}}class p1 extends Ws{constructor(e,n=gi,i=Gr,r,s,a=Wt,o=Wt,c,l=Fi){const h={width:e,height:e,depth:1},f=[h,h,h,h,h,h];super(e,e,n,i,r,s,a,o,c,l),this.image=f,this.isCubeDepthTexture=!0,this.isCubeTexture=!0}get images(){return this.image}set images(e){this.image=e}}class Hx extends an{constructor(e=null){super(),this.sourceTexture=e,this.isExternalTexture=!0}copy(e){return super.copy(e),this.sourceTexture=e.sourceTexture,this}}class oo extends on{constructor(e=1,n=1,i=1,r=1,s=1,a=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:n,depth:i,widthSegments:r,heightSegments:s,depthSegments:a};const o=this;r=Math.floor(r),s=Math.floor(s),a=Math.floor(a);const c=[],l=[],h=[],f=[];let u=0,p=0;m("z","y","x",-1,-1,i,n,e,a,s,0),m("z","y","x",1,-1,i,n,-e,a,s,1),m("x","z","y",1,1,e,i,n,r,a,2),m("x","z","y",1,-1,e,i,-n,r,a,3),m("x","y","z",1,-1,e,n,i,r,s,4),m("x","y","z",-1,-1,e,n,-i,r,s,5),this.setIndex(c),this.setAttribute("position",new Gt(l,3)),this.setAttribute("normal",new Gt(h,3)),this.setAttribute("uv",new Gt(f,2));function m(y,x,d,v,w,M,E,T,C,_,R){const P=M/C,A=E/_,L=M/2,G=E/2,j=T/2,k=C+1,K=_+1;let B=0,U=0;const X=new z;for(let ee=0;ee<K;ee++){const ie=ee*A-G;for(let oe=0;oe<k;oe++){const Ve=oe*P-L;X[y]=Ve*v,X[x]=ie*w,X[d]=j,l.push(X.x,X.y,X.z),X[y]=0,X[x]=0,X[d]=T>0?1:-1,h.push(X.x,X.y,X.z),f.push(oe/C),f.push(1-ee/_),B+=1}}for(let ee=0;ee<_;ee++)for(let ie=0;ie<C;ie++){const oe=u+ie+k*ee,Ve=u+ie+k*(ee+1),Oe=u+(ie+1)+k*(ee+1),He=u+(ie+1)+k*ee;c.push(oe,Ve,He),c.push(Ve,Oe,He),U+=6}o.addGroup(p,U,R),p+=U,u+=B}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new oo(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}}class vh extends on{constructor(e=[],n=[],i=1,r=0){super(),this.type="PolyhedronGeometry",this.parameters={vertices:e,indices:n,radius:i,detail:r};const s=[],a=[];o(r),l(i),h(),this.setAttribute("position",new Gt(s,3)),this.setAttribute("normal",new Gt(s.slice(),3)),this.setAttribute("uv",new Gt(a,2)),r===0?this.computeVertexNormals():this.normalizeNormals();function o(v){const w=new z,M=new z,E=new z;for(let T=0;T<n.length;T+=3)p(n[T+0],w),p(n[T+1],M),p(n[T+2],E),c(w,M,E,v)}function c(v,w,M,E){const T=E+1,C=[];for(let _=0;_<=T;_++){C[_]=[];const R=v.clone().lerp(M,_/T),P=w.clone().lerp(M,_/T),A=T-_;for(let L=0;L<=A;L++)L===0&&_===T?C[_][L]=R:C[_][L]=R.clone().lerp(P,L/A)}for(let _=0;_<T;_++)for(let R=0;R<2*(T-_)-1;R++){const P=Math.floor(R/2);R%2===0?(u(C[_][P+1]),u(C[_+1][P]),u(C[_][P])):(u(C[_][P+1]),u(C[_+1][P+1]),u(C[_+1][P]))}}function l(v){const w=new z;for(let M=0;M<s.length;M+=3)w.x=s[M+0],w.y=s[M+1],w.z=s[M+2],w.normalize().multiplyScalar(v),s[M+0]=w.x,s[M+1]=w.y,s[M+2]=w.z}function h(){const v=new z;for(let w=0;w<s.length;w+=3){v.x=s[w+0],v.y=s[w+1],v.z=s[w+2];const M=x(v)/2/Math.PI+.5,E=d(v)/Math.PI+.5;a.push(M,1-E)}m(),f()}function f(){for(let v=0;v<a.length;v+=6){const w=a[v+0],M=a[v+2],E=a[v+4],T=Math.max(w,M,E),C=Math.min(w,M,E);T>.9&&C<.1&&(w<.2&&(a[v+0]+=1),M<.2&&(a[v+2]+=1),E<.2&&(a[v+4]+=1))}}function u(v){s.push(v.x,v.y,v.z)}function p(v,w){const M=v*3;w.x=e[M+0],w.y=e[M+1],w.z=e[M+2]}function m(){const v=new z,w=new z,M=new z,E=new z,T=new st,C=new st,_=new st;for(let R=0,P=0;R<s.length;R+=9,P+=6){v.set(s[R+0],s[R+1],s[R+2]),w.set(s[R+3],s[R+4],s[R+5]),M.set(s[R+6],s[R+7],s[R+8]),T.set(a[P+0],a[P+1]),C.set(a[P+2],a[P+3]),_.set(a[P+4],a[P+5]),E.copy(v).add(w).add(M).divideScalar(3);const A=x(E);y(T,P+0,v,A),y(C,P+2,w,A),y(_,P+4,M,A)}}function y(v,w,M,E){E<0&&v.x===1&&(a[w]=v.x-1),M.x===0&&M.z===0&&(a[w]=E/2/Math.PI+.5)}function x(v){return Math.atan2(v.z,-v.x)}function d(v){return Math.atan2(-v.y,Math.sqrt(v.x*v.x+v.z*v.z))}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new vh(e.vertices,e.indices,e.radius,e.detail)}}class _h extends vh{constructor(e=1,n=0){const i=(1+Math.sqrt(5))/2,r=[-1,i,0,1,i,0,-1,-i,0,1,-i,0,0,-1,i,0,1,i,0,-1,-i,0,1,-i,i,0,-1,i,0,1,-i,0,-1,-i,0,1],s=[0,11,5,0,5,1,0,1,7,0,7,10,0,10,11,1,5,9,5,11,4,11,10,2,10,7,6,7,1,8,3,9,4,3,4,2,3,2,6,3,6,8,3,8,9,4,9,5,2,4,11,6,2,10,8,6,7,9,8,1];super(r,s,e,n),this.type="IcosahedronGeometry",this.parameters={radius:e,detail:n}}static fromJSON(e){return new _h(e.radius,e.detail)}}class gc extends on{constructor(e=1,n=1,i=1,r=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:n,widthSegments:i,heightSegments:r};const s=e/2,a=n/2,o=Math.floor(i),c=Math.floor(r),l=o+1,h=c+1,f=e/o,u=n/c,p=[],m=[],y=[],x=[];for(let d=0;d<h;d++){const v=d*u-a;for(let w=0;w<l;w++){const M=w*f-s;m.push(M,-v,0),y.push(0,0,1),x.push(w/o),x.push(1-d/c)}}for(let d=0;d<c;d++)for(let v=0;v<o;v++){const w=v+l*d,M=v+l*(d+1),E=v+1+l*(d+1),T=v+1+l*d;p.push(w,M,T),p.push(M,E,T)}this.setIndex(p),this.setAttribute("position",new Gt(m,3)),this.setAttribute("normal",new Gt(y,3)),this.setAttribute("uv",new Gt(x,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new gc(e.width,e.height,e.widthSegments,e.heightSegments)}}class yh extends on{constructor(e=.5,n=1,i=32,r=1,s=0,a=Math.PI*2){super(),this.type="RingGeometry",this.parameters={innerRadius:e,outerRadius:n,thetaSegments:i,phiSegments:r,thetaStart:s,thetaLength:a},i=Math.max(3,i),r=Math.max(1,r);const o=[],c=[],l=[],h=[];let f=e;const u=(n-e)/r,p=new z,m=new st;for(let y=0;y<=r;y++){for(let x=0;x<=i;x++){const d=s+x/i*a;p.x=f*Math.cos(d),p.y=f*Math.sin(d),c.push(p.x,p.y,p.z),l.push(0,0,1),m.x=(p.x/n+1)/2,m.y=(p.y/n+1)/2,h.push(m.x,m.y)}f+=u}for(let y=0;y<r;y++){const x=y*(i+1);for(let d=0;d<i;d++){const v=d+x,w=v,M=v+i+1,E=v+i+2,T=v+1;o.push(w,M,T),o.push(M,E,T)}}this.setIndex(o),this.setAttribute("position",new Gt(c,3)),this.setAttribute("normal",new Gt(l,3)),this.setAttribute("uv",new Gt(h,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new yh(e.innerRadius,e.outerRadius,e.thetaSegments,e.phiSegments,e.thetaStart,e.thetaLength)}}class Sh extends on{constructor(e=1,n=32,i=16,r=0,s=Math.PI*2,a=0,o=Math.PI){super(),this.type="SphereGeometry",this.parameters={radius:e,widthSegments:n,heightSegments:i,phiStart:r,phiLength:s,thetaStart:a,thetaLength:o},n=Math.max(3,Math.floor(n)),i=Math.max(2,Math.floor(i));const c=Math.min(a+o,Math.PI);let l=0;const h=[],f=new z,u=new z,p=[],m=[],y=[],x=[];for(let d=0;d<=i;d++){const v=[],w=d/i,M=a+w*o,E=e*Math.cos(M),T=Math.sqrt(e*e-E*E);let C=0;d===0&&a===0?C=.5/n:d===i&&c===Math.PI&&(C=-.5/n);for(let _=0;_<=n;_++){const R=_/n,P=r+R*s;f.x=-T*Math.cos(P),f.y=E,f.z=T*Math.sin(P),m.push(f.x,f.y,f.z),u.copy(f).normalize(),y.push(u.x,u.y,u.z),x.push(R+C,1-w),v.push(l++)}h.push(v)}for(let d=0;d<i;d++)for(let v=0;v<n;v++){const w=h[d][v+1],M=h[d][v],E=h[d+1][v],T=h[d+1][v+1];(d!==0||a>0)&&p.push(w,M,T),(d!==i-1||c<Math.PI)&&p.push(M,E,T)}this.setIndex(p),this.setAttribute("position",new Gt(m,3)),this.setAttribute("normal",new Gt(y,3)),this.setAttribute("uv",new Gt(x,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Sh(e.radius,e.widthSegments,e.heightSegments,e.phiStart,e.phiLength,e.thetaStart,e.thetaLength)}}function js(t){const e={};for(const n in t){e[n]={};for(const i in t[n]){const r=t[n][i];if(_m(r))r.isRenderTargetTexture?(We("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[n][i]=null):e[n][i]=r.clone();else if(Array.isArray(r))if(_m(r[0])){const s=[];for(let a=0,o=r.length;a<o;a++)s[a]=r[a].clone();e[n][i]=s}else e[n][i]=r.slice();else e[n][i]=r}}return e}function nn(t){const e={};for(let n=0;n<t.length;n++){const i=js(t[n]);for(const r in i)e[r]=i[r]}return e}function _m(t){return t&&(t.isColor||t.isMatrix3||t.isMatrix4||t.isVector2||t.isVector3||t.isVector4||t.isTexture||t.isQuaternion)}function m1(t){const e=[];for(let n=0;n<t.length;n++)e.push(t[n].clone());return e}function Wx(t){const e=t.getRenderTarget();return e===null?t.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:rt.workingColorSpace}const g1={clone:js,merge:nn};var x1=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,v1=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class xi extends ao{constructor(e){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=x1,this.fragmentShader=v1,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=js(e.uniforms),this.uniformsGroups=m1(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this.defaultAttributeValues=Object.assign({},e.defaultAttributeValues),this.index0AttributeName=e.index0AttributeName,this.uniformsNeedUpdate=e.uniformsNeedUpdate,this}toJSON(e){const n=super.toJSON(e);n.glslVersion=this.glslVersion,n.uniforms={};for(const r in this.uniforms){const a=this.uniforms[r].value;a&&a.isTexture?n.uniforms[r]={type:"t",value:a.toJSON(e).uuid}:a&&a.isColor?n.uniforms[r]={type:"c",value:a.getHex()}:a&&a.isVector2?n.uniforms[r]={type:"v2",value:a.toArray()}:a&&a.isVector3?n.uniforms[r]={type:"v3",value:a.toArray()}:a&&a.isVector4?n.uniforms[r]={type:"v4",value:a.toArray()}:a&&a.isMatrix3?n.uniforms[r]={type:"m3",value:a.toArray()}:a&&a.isMatrix4?n.uniforms[r]={type:"m4",value:a.toArray()}:n.uniforms[r]={value:a}}Object.keys(this.defines).length>0&&(n.defines=this.defines),n.vertexShader=this.vertexShader,n.fragmentShader=this.fragmentShader,n.lights=this.lights,n.clipping=this.clipping;const i={};for(const r in this.extensions)this.extensions[r]===!0&&(i[r]=!0);return Object.keys(i).length>0&&(n.extensions=i),n}fromJSON(e,n){if(super.fromJSON(e,n),e.uniforms!==void 0)for(const i in e.uniforms){const r=e.uniforms[i];switch(this.uniforms[i]={},r.type){case"t":this.uniforms[i].value=n[r.value]||null;break;case"c":this.uniforms[i].value=new tt().setHex(r.value);break;case"v2":this.uniforms[i].value=new st().fromArray(r.value);break;case"v3":this.uniforms[i].value=new z().fromArray(r.value);break;case"v4":this.uniforms[i].value=new Ct().fromArray(r.value);break;case"m3":this.uniforms[i].value=new Ye().fromArray(r.value);break;case"m4":this.uniforms[i].value=new Lt().fromArray(r.value);break;default:this.uniforms[i].value=r.value}}if(e.defines!==void 0&&(this.defines=e.defines),e.vertexShader!==void 0&&(this.vertexShader=e.vertexShader),e.fragmentShader!==void 0&&(this.fragmentShader=e.fragmentShader),e.glslVersion!==void 0&&(this.glslVersion=e.glslVersion),e.extensions!==void 0)for(const i in e.extensions)this.extensions[i]=e.extensions[i];return e.lights!==void 0&&(this.lights=e.lights),e.clipping!==void 0&&(this.clipping=e.clipping),this}}class _1 extends xi{constructor(e){super(e),this.isRawShaderMaterial=!0,this.type="RawShaderMaterial"}}class y1 extends ao{constructor(e){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=xS,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}}class S1 extends ao{constructor(e){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}}const Yo=new z,Ko=new Qs,ri=new z;class jx extends gn{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new Lt,this.projectionMatrix=new Lt,this.projectionMatrixInverse=new Lt,this.coordinateSystem=di,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(e,n){return super.copy(e,n),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorld.decompose(Yo,Ko,ri),ri.x===1&&ri.y===1&&ri.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(Yo,Ko,ri.set(1,1,1)).invert()}updateWorldMatrix(e,n,i=!1){super.updateWorldMatrix(e,n,i),this.matrixWorld.decompose(Yo,Ko,ri),ri.x===1&&ri.y===1&&ri.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(Yo,Ko,ri.set(1,1,1)).invert()}clone(){return new this.constructor().copy(this)}}const qi=new z,ym=new st,Sm=new st;class Dn extends jx{constructor(e=50,n=1,i=.1,r=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=i,this.far=r,this.focus=10,this.aspect=n,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,n){return super.copy(e,n),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){const n=.5*this.getFilmHeight()/e;this.fov=Qa*2*Math.atan(n),this.updateProjectionMatrix()}getFocalLength(){const e=Math.tan(Na*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return Qa*2*Math.atan(Math.tan(Na*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,n,i){qi.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(qi.x,qi.y).multiplyScalar(-e/qi.z),qi.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),i.set(qi.x,qi.y).multiplyScalar(-e/qi.z)}getViewSize(e,n){return this.getViewBounds(e,ym,Sm),n.subVectors(Sm,ym)}setViewOffset(e,n,i,r,s,a){this.aspect=e/n,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=n,this.view.offsetX=i,this.view.offsetY=r,this.view.width=s,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=this.near;let n=e*Math.tan(Na*.5*this.fov)/this.zoom,i=2*n,r=this.aspect*i,s=-.5*r;const a=this.view;if(this.view!==null&&this.view.enabled){const c=a.fullWidth,l=a.fullHeight;s+=a.offsetX*r/c,n-=a.offsetY*i/l,r*=a.width/c,i*=a.height/l}const o=this.filmOffset;o!==0&&(s+=e*o/this.getFilmWidth()),this.projectionMatrix.makePerspective(s,s+r,n,n-i,e,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const n=super.toJSON(e);return n.object.fov=this.fov,n.object.zoom=this.zoom,n.object.near=this.near,n.object.far=this.far,n.object.focus=this.focus,n.object.aspect=this.aspect,this.view!==null&&(n.object.view=Object.assign({},this.view)),n.object.filmGauge=this.filmGauge,n.object.filmOffset=this.filmOffset,n}}class Xx extends jx{constructor(e=-1,n=1,i=1,r=-1,s=.1,a=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=n,this.top=i,this.bottom=r,this.near=s,this.far=a,this.updateProjectionMatrix()}copy(e,n){return super.copy(e,n),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,n,i,r,s,a){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=n,this.view.offsetX=i,this.view.offsetY=r,this.view.width=s,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=(this.right-this.left)/(2*this.zoom),n=(this.top-this.bottom)/(2*this.zoom),i=(this.right+this.left)/2,r=(this.top+this.bottom)/2;let s=i-e,a=i+e,o=r+n,c=r-n;if(this.view!==null&&this.view.enabled){const l=(this.right-this.left)/this.view.fullWidth/this.zoom,h=(this.top-this.bottom)/this.view.fullHeight/this.zoom;s+=l*this.view.offsetX,a=s+l*this.view.width,o-=h*this.view.offsetY,c=o-h*this.view.height}this.projectionMatrix.makeOrthographic(s,a,o,c,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const n=super.toJSON(e);return n.object.zoom=this.zoom,n.object.left=this.left,n.object.right=this.right,n.object.top=this.top,n.object.bottom=this.bottom,n.object.near=this.near,n.object.far=this.far,this.view!==null&&(n.object.view=Object.assign({},this.view)),n}}const cs=-90,us=1;class M1 extends gn{constructor(e,n,i){super(),this.type="CubeCamera",this.renderTarget=i,this.coordinateSystem=null,this.activeMipmapLevel=0;const r=new Dn(cs,us,e,n);r.layers=this.layers,this.add(r);const s=new Dn(cs,us,e,n);s.layers=this.layers,this.add(s);const a=new Dn(cs,us,e,n);a.layers=this.layers,this.add(a);const o=new Dn(cs,us,e,n);o.layers=this.layers,this.add(o);const c=new Dn(cs,us,e,n);c.layers=this.layers,this.add(c);const l=new Dn(cs,us,e,n);l.layers=this.layers,this.add(l)}updateCoordinateSystem(){const e=this.coordinateSystem,n=this.children.concat(),[i,r,s,a,o,c]=n;for(const l of n)this.remove(l);if(e===di)i.up.set(0,1,0),i.lookAt(1,0,0),r.up.set(0,1,0),r.lookAt(-1,0,0),s.up.set(0,0,-1),s.lookAt(0,1,0),a.up.set(0,0,1),a.lookAt(0,-1,0),o.up.set(0,1,0),o.lookAt(0,0,1),c.up.set(0,1,0),c.lookAt(0,0,-1);else if(e===$l)i.up.set(0,-1,0),i.lookAt(-1,0,0),r.up.set(0,-1,0),r.lookAt(1,0,0),s.up.set(0,0,1),s.lookAt(0,1,0),a.up.set(0,0,-1),a.lookAt(0,-1,0),o.up.set(0,-1,0),o.lookAt(0,0,1),c.up.set(0,-1,0),c.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(const l of n)this.add(l),l.updateMatrixWorld()}update(e,n){this.parent===null&&this.updateMatrixWorld();const{renderTarget:i,activeMipmapLevel:r}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());const[s,a,o,c,l,h]=this.children,f=e.getRenderTarget(),u=e.getActiveCubeFace(),p=e.getActiveMipmapLevel(),m=e.xr.enabled;e.xr.enabled=!1;const y=i.texture.generateMipmaps;i.texture.generateMipmaps=!1;let x=!1;e.isWebGLRenderer===!0?x=e.state.buffers.depth.getReversed():x=e.reversedDepthBuffer,e.setRenderTarget(i,0,r),x&&e.autoClear===!1&&e.clearDepth(),e.render(n,s),e.setRenderTarget(i,1,r),x&&e.autoClear===!1&&e.clearDepth(),e.render(n,a),e.setRenderTarget(i,2,r),x&&e.autoClear===!1&&e.clearDepth(),e.render(n,o),e.setRenderTarget(i,3,r),x&&e.autoClear===!1&&e.clearDepth(),e.render(n,c),e.setRenderTarget(i,4,r),x&&e.autoClear===!1&&e.clearDepth(),e.render(n,l),i.texture.generateMipmaps=y,e.setRenderTarget(i,5,r),x&&e.autoClear===!1&&e.clearDepth(),e.render(n,h),e.setRenderTarget(f,u,p),e.xr.enabled=m,i.texture.needsPMREMUpdate=!0}}class w1 extends Dn{constructor(e=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=e}}let E1=class{constructor(e=!0){this.autoStart=e,this.startTime=0,this.oldTime=0,this.elapsedTime=0,this.running=!1,We("Clock: This module has been deprecated. Please use THREE.Timer instead.")}start(){this.startTime=performance.now(),this.oldTime=this.startTime,this.elapsedTime=0,this.running=!0}stop(){this.getElapsedTime(),this.running=!1,this.autoStart=!1}getElapsedTime(){return this.getDelta(),this.elapsedTime}getDelta(){let e=0;if(this.autoStart&&!this.running)return this.start(),0;if(this.running){const n=performance.now();e=(n-this.oldTime)/1e3,this.oldTime=n,this.elapsedTime+=e}return e}};const Ah=class Ah{constructor(e,n,i,r){this.elements=[1,0,0,1],e!==void 0&&this.set(e,n,i,r)}identity(){return this.set(1,0,0,1),this}fromArray(e,n=0){for(let i=0;i<4;i++)this.elements[i]=e[i+n];return this}set(e,n,i,r){const s=this.elements;return s[0]=e,s[2]=n,s[1]=i,s[3]=r,this}};Ah.prototype.isMatrix2=!0;let Mm=Ah;function wm(t,e,n,i){const r=T1(i);switch(n){case Px:return t*e;case Dx:return t*e/r.components*r.byteLength;case dh:return t*e/r.components*r.byteLength;case Hr:return t*e*2/r.components*r.byteLength;case fh:return t*e*2/r.components*r.byteLength;case Lx:return t*e*3/r.components*r.byteLength;case qn:return t*e*4/r.components*r.byteLength;case hh:return t*e*4/r.components*r.byteLength;case hl:case pl:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*8;case ml:case gl:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case Nd:case Ld:return Math.max(t,16)*Math.max(e,8)/4;case Rd:case Pd:return Math.max(t,8)*Math.max(e,8)/2;case Dd:case Id:case Fd:case kd:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*8;case Ud:case Hl:case Od:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case Bd:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case zd:return Math.floor((t+4)/5)*Math.floor((e+3)/4)*16;case Vd:return Math.floor((t+4)/5)*Math.floor((e+4)/5)*16;case Gd:return Math.floor((t+5)/6)*Math.floor((e+4)/5)*16;case Hd:return Math.floor((t+5)/6)*Math.floor((e+5)/6)*16;case Wd:return Math.floor((t+7)/8)*Math.floor((e+4)/5)*16;case jd:return Math.floor((t+7)/8)*Math.floor((e+5)/6)*16;case Xd:return Math.floor((t+7)/8)*Math.floor((e+7)/8)*16;case $d:return Math.floor((t+9)/10)*Math.floor((e+4)/5)*16;case qd:return Math.floor((t+9)/10)*Math.floor((e+5)/6)*16;case Yd:return Math.floor((t+9)/10)*Math.floor((e+7)/8)*16;case Kd:return Math.floor((t+9)/10)*Math.floor((e+9)/10)*16;case Zd:return Math.floor((t+11)/12)*Math.floor((e+9)/10)*16;case Qd:return Math.floor((t+11)/12)*Math.floor((e+11)/12)*16;case Jd:case ef:case tf:return Math.ceil(t/4)*Math.ceil(e/4)*16;case nf:case rf:return Math.ceil(t/4)*Math.ceil(e/4)*8;case Wl:case sf:return Math.ceil(t/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${n} format.`)}function T1(t){switch(t){case In:case Ax:return{byteLength:1,components:1};case Ka:case Cx:case Ui:return{byteLength:2,components:1};case ch:case uh:return{byteLength:2,components:4};case gi:case lh:case ui:return{byteLength:4,components:1};case Rx:case Nx:return{byteLength:4,components:3}}throw new Error(`THREE.TextureUtils: Unknown texture type ${t}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:oh}}));typeof window<"u"&&(window.__THREE__?We("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=oh);/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */function $x(){let t=null,e=!1,n=null,i=null;function r(s,a){n(s,a),i=t.requestAnimationFrame(r)}return{start:function(){e!==!0&&n!==null&&t!==null&&(i=t.requestAnimationFrame(r),e=!0)},stop:function(){t!==null&&t.cancelAnimationFrame(i),e=!1},setAnimationLoop:function(s){n=s},setContext:function(s){t=s}}}function b1(t){const e=new WeakMap;function n(o,c){const l=o.array,h=o.usage,f=l.byteLength,u=t.createBuffer();t.bindBuffer(c,u),t.bufferData(c,l,h),o.onUploadCallback();let p;if(l instanceof Float32Array)p=t.FLOAT;else if(typeof Float16Array<"u"&&l instanceof Float16Array)p=t.HALF_FLOAT;else if(l instanceof Uint16Array)o.isFloat16BufferAttribute?p=t.HALF_FLOAT:p=t.UNSIGNED_SHORT;else if(l instanceof Int16Array)p=t.SHORT;else if(l instanceof Uint32Array)p=t.UNSIGNED_INT;else if(l instanceof Int32Array)p=t.INT;else if(l instanceof Int8Array)p=t.BYTE;else if(l instanceof Uint8Array)p=t.UNSIGNED_BYTE;else if(l instanceof Uint8ClampedArray)p=t.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+l);return{buffer:u,type:p,bytesPerElement:l.BYTES_PER_ELEMENT,version:o.version,size:f}}function i(o,c,l){const h=c.array,f=c.updateRanges;if(t.bindBuffer(l,o),f.length===0)t.bufferSubData(l,0,h);else{f.sort((p,m)=>p.start-m.start);let u=0;for(let p=1;p<f.length;p++){const m=f[u],y=f[p];y.start<=m.start+m.count+1?m.count=Math.max(m.count,y.start+y.count-m.start):(++u,f[u]=y)}f.length=u+1;for(let p=0,m=f.length;p<m;p++){const y=f[p];t.bufferSubData(l,y.start*h.BYTES_PER_ELEMENT,h,y.start,y.count)}c.clearUpdateRanges()}c.onUploadCallback()}function r(o){return o.isInterleavedBufferAttribute&&(o=o.data),e.get(o)}function s(o){o.isInterleavedBufferAttribute&&(o=o.data);const c=e.get(o);c&&(t.deleteBuffer(c.buffer),e.delete(o))}function a(o,c){if(o.isInterleavedBufferAttribute&&(o=o.data),o.isGLBufferAttribute){const h=e.get(o);(!h||h.version<o.version)&&e.set(o,{buffer:o.buffer,type:o.type,bytesPerElement:o.elementSize,version:o.version});return}const l=e.get(o);if(l===void 0)e.set(o,n(o,c));else if(l.version<o.version){if(l.size!==o.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");i(l.buffer,o,c),l.version=o.version}}return{get:r,remove:s,update:a}}var A1=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,C1=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,R1=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,N1=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,P1=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,L1=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,D1=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,I1=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,U1=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec4 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 );
	}
#endif`,F1=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,k1=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,O1=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,B1=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,z1=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,V1=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,G1=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,H1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,W1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,j1=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,X1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#endif`,$1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#endif`,q1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec4 vColor;
#endif`,Y1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec4( 1.0 );
#endif
#ifdef USE_COLOR_ALPHA
	vColor *= color;
#elif defined( USE_COLOR )
	vColor.rgb *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.rgb *= instanceColor.rgb;
#endif
#ifdef USE_BATCHING_COLOR
	vColor *= getBatchingColor( getIndirectIndex( gl_DrawID ) );
#endif`,K1=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
#define inverseTransformDirection transformDirectionByInverseViewMatrix
vec3 transformNormalByInverseViewMatrix( in vec3 normal, in mat4 viewMatrix ) {
	return normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
}
vec3 transformDirectionByInverseViewMatrix( in vec3 dir, in mat4 viewMatrix ) {
	return normalize( ( vec4( dir, 0.0 ) * viewMatrix ).xyz );
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,Z1=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,Q1=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
#endif`,J1=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,eM=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,tM=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,nM=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,iM="gl_FragColor = linearToOutputTexel( gl_FragColor );",rM=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,sM=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * reflectVec );
		#ifdef ENVMAP_BLENDING_MULTIPLY
			outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_MIX )
			outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_ADD )
			outgoingLight += envColor.xyz * specularStrength * reflectivity;
		#endif
	#endif
#endif`,aM=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
#endif`,oM=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,lM=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,cM=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,uM=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,dM=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,fM=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,hM=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,pM=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,mM=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,gM=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,xM=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,vM=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif
#include <lightprobes_pars_fragment>`,_M=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, pow4( roughness ) ) );
			reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,yM=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,SM=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,MM=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,wM=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,EM=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.diffuseContribution = diffuseColor.rgb * ( 1.0 - metalnessFactor );
material.metalness = metalnessFactor;
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor;
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = vec3( 0.04 );
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.0001, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,TM=`uniform sampler2D dfgLUT;
struct PhysicalMaterial {
	vec3 diffuseColor;
	vec3 diffuseContribution;
	vec3 specularColor;
	vec3 specularColorBlended;
	float roughness;
	float metalness;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
		vec3 iridescenceFresnelDielectric;
		vec3 iridescenceFresnelMetallic;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		return 0.5 / max( gv + gl, EPSILON );
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColorBlended;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transpose( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float rInv = 1.0 / ( roughness + 0.1 );
	float a = -1.9362 + 1.0678 * roughness + 0.4573 * r2 - 0.8469 * rInv;
	float b = -0.6014 + 0.5538 * roughness - 0.4670 * r2 - 0.1255 * rInv;
	float DG = exp( a * dotNV + b );
	return saturate( DG );
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = texture2D( dfgLUT, vec2( roughness, dotNV ) ).rg;
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = texture2D( dfgLUT, vec2( roughness, dotNV ) ).rg;
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
vec3 BRDF_GGX_Multiscatter( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 singleScatter = BRDF_GGX( lightDir, viewDir, normal, material );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 dfgV = texture2D( dfgLUT, vec2( material.roughness, dotNV ) ).rg;
	vec2 dfgL = texture2D( dfgLUT, vec2( material.roughness, dotNL ) ).rg;
	vec3 FssEss_V = material.specularColorBlended * dfgV.x + material.specularF90 * dfgV.y;
	vec3 FssEss_L = material.specularColorBlended * dfgL.x + material.specularF90 * dfgL.y;
	float Ess_V = dfgV.x + dfgV.y;
	float Ess_L = dfgL.x + dfgL.y;
	float Ems_V = 1.0 - Ess_V;
	float Ems_L = 1.0 - Ess_L;
	vec3 Favg = material.specularColorBlended + ( 1.0 - material.specularColorBlended ) * 0.047619;
	vec3 Fms = FssEss_V * FssEss_L * Favg / ( 1.0 - Ems_V * Ems_L * Favg + EPSILON );
	float compensationFactor = Ems_V * Ems_L;
	vec3 multiScatter = Fms * compensationFactor;
	return singleScatter + multiScatter;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColorBlended * t2.x + ( material.specularF90 - material.specularColorBlended ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseContribution * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
		#ifdef USE_CLEARCOAT
			vec3 Ncc = geometryClearcoatNormal;
			vec2 uvClearcoat = LTC_Uv( Ncc, viewDir, material.clearcoatRoughness );
			vec4 t1Clearcoat = texture2D( ltc_1, uvClearcoat );
			vec4 t2Clearcoat = texture2D( ltc_2, uvClearcoat );
			mat3 mInvClearcoat = mat3(
				vec3( t1Clearcoat.x, 0, t1Clearcoat.y ),
				vec3(             0, 1,             0 ),
				vec3( t1Clearcoat.z, 0, t1Clearcoat.w )
			);
			vec3 fresnelClearcoat = material.clearcoatF0 * t2Clearcoat.x + ( material.clearcoatF90 - material.clearcoatF0 ) * t2Clearcoat.y;
			clearcoatSpecularDirect += lightColor * fresnelClearcoat * LTC_Evaluate( Ncc, viewDir, position, mInvClearcoat, rectCoords );
		#endif
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
 
 		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
 
 		float sheenAlbedoV = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
 		float sheenAlbedoL = IBLSheenBRDF( geometryNormal, directLight.direction, material.sheenRoughness );
 
 		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * max( sheenAlbedoV, sheenAlbedoL );
 
 		irradiance *= sheenEnergyComp;
 
 	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX_Multiscatter( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseContribution );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 diffuse = irradiance * BRDF_Lambert( material.diffuseContribution );
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		diffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectDiffuse += diffuse;
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness ) * RECIPROCAL_PI;
 	#endif
	vec3 singleScatteringDielectric = vec3( 0.0 );
	vec3 multiScatteringDielectric = vec3( 0.0 );
	vec3 singleScatteringMetallic = vec3( 0.0 );
	vec3 multiScatteringMetallic = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnelDielectric, material.roughness, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.diffuseColor, material.specularF90, material.iridescence, material.iridescenceFresnelMetallic, material.roughness, singleScatteringMetallic, multiScatteringMetallic );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscattering( geometryNormal, geometryViewDir, material.diffuseColor, material.specularF90, material.roughness, singleScatteringMetallic, multiScatteringMetallic );
	#endif
	vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );
	vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );
	vec3 totalScatteringDielectric = singleScatteringDielectric + multiScatteringDielectric;
	vec3 diffuse = material.diffuseContribution * ( 1.0 - totalScatteringDielectric );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	vec3 indirectSpecular = radiance * singleScattering;
	indirectSpecular += multiScattering * cosineWeightedIrradiance;
	vec3 indirectDiffuse = diffuse * cosineWeightedIrradiance;
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		indirectSpecular *= sheenEnergyComp;
		indirectDiffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectSpecular += indirectSpecular;
	reflectedLight.indirectDiffuse += indirectDiffuse;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,bM=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnelDielectric = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceFresnelMetallic = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.diffuseColor );
		material.iridescenceFresnel = mix( material.iridescenceFresnelDielectric, material.iridescenceFresnelMetallic, material.metalness );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS ) && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
	#ifdef USE_LIGHT_PROBES_GRID
		vec3 probeWorldPos = ( ( vec4( geometryPosition, 1.0 ) - viewMatrix[ 3 ] ) * viewMatrix ).xyz;
		vec3 probeWorldNormal = transformNormalByInverseViewMatrix( geometryNormal, viewMatrix );
		irradiance += getLightProbeGridIrradiance( probeWorldPos, probeWorldNormal );
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,AM=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_CUBE_UV )
		#if defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG )
			iblIrradiance += getIBLIrradiance( geometryNormal );
		#endif
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,CM=`#if defined( RE_IndirectDiffuse )
	#if defined( LAMBERT ) || defined( PHONG )
		irradiance += iblIrradiance;
	#endif
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,RM=`#ifdef USE_LIGHT_PROBES_GRID
uniform highp sampler3D probesSH;
uniform vec3 probesMin;
uniform vec3 probesMax;
uniform vec3 probesResolution;
vec3 getLightProbeGridIrradiance( vec3 worldPos, vec3 worldNormal ) {
	vec3 res = probesResolution;
	vec3 gridRange = probesMax - probesMin;
	vec3 resMinusOne = res - 1.0;
	vec3 probeSpacing = gridRange / resMinusOne;
	vec3 samplePos = worldPos + worldNormal * probeSpacing * 0.5;
	vec3 uvw = clamp( ( samplePos - probesMin ) / gridRange, 0.0, 1.0 );
	uvw = uvw * resMinusOne / res + 0.5 / res;
	float nz          = res.z;
	float paddedSlices = nz + 2.0;
	float atlasDepth  = 7.0 * paddedSlices;
	float uvZBase     = uvw.z * nz + 1.0;
	vec4 s0 = texture( probesSH, vec3( uvw.xy, ( uvZBase                       ) / atlasDepth ) );
	vec4 s1 = texture( probesSH, vec3( uvw.xy, ( uvZBase +       paddedSlices   ) / atlasDepth ) );
	vec4 s2 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 2.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s3 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 3.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s4 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 4.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s5 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 5.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s6 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 6.0 * paddedSlices   ) / atlasDepth ) );
	vec3 c0 = s0.xyz;
	vec3 c1 = vec3( s0.w, s1.xy );
	vec3 c2 = vec3( s1.zw, s2.x );
	vec3 c3 = s2.yzw;
	vec3 c4 = s3.xyz;
	vec3 c5 = vec3( s3.w, s4.xy );
	vec3 c6 = vec3( s4.zw, s5.x );
	vec3 c7 = s5.yzw;
	vec3 c8 = s6.xyz;
	float x = worldNormal.x, y = worldNormal.y, z = worldNormal.z;
	vec3 result = c0 * 0.886227;
	result += c1 * 2.0 * 0.511664 * y;
	result += c2 * 2.0 * 0.511664 * z;
	result += c3 * 2.0 * 0.511664 * x;
	result += c4 * 2.0 * 0.429043 * x * y;
	result += c5 * 2.0 * 0.429043 * y * z;
	result += c6 * ( 0.743125 * z * z - 0.247708 );
	result += c7 * 2.0 * 0.429043 * x * z;
	result += c8 * 0.429043 * ( x * x - y * y );
	return max( result, vec3( 0.0 ) );
}
#endif`,NM=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,PM=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,LM=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,DM=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,IM=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,UM=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,FM=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,kM=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,OM=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,BM=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,zM=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,VM=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,GM=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,HM=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,WM=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,jM=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#ifdef DOUBLE_SIDED
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#ifdef DOUBLE_SIDED
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,XM=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#if defined( USE_PACKED_NORMALMAP )
		mapN = vec3( mapN.xy, sqrt( saturate( 1.0 - dot( mapN.xy, mapN.xy ) ) ) );
	#endif
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,$M=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,qM=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,YM=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
		#ifdef FLIP_SIDED
			vBitangent = - vBitangent;
		#endif
	#endif
#endif`,KM=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,ZM=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,QM=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,JM=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,ew=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,tw=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,nw=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	#ifdef USE_REVERSED_DEPTH_BUFFER
	
		return depth * ( far - near ) - far;
	#else
		return depth * ( near - far ) - near;
	#endif
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	
	#ifdef USE_REVERSED_DEPTH_BUFFER
		return ( near * far ) / ( ( near - far ) * depth - near );
	#else
		return ( near * far ) / ( ( far - near ) * depth - far );
	#endif
}`,iw=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,rw=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,sw=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,aw=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,ow=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,lw=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,cw=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#else
			uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#endif
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#else
			uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#endif
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform samplerCubeShadow pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#elif defined( SHADOWMAP_TYPE_BASIC )
			uniform samplerCube pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#endif
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float interleavedGradientNoise( vec2 position ) {
			return fract( 52.9829189 * fract( dot( position, vec2( 0.06711056, 0.00583715 ) ) ) );
		}
		vec2 vogelDiskSample( int sampleIndex, int samplesCount, float phi ) {
			const float goldenAngle = 2.399963229728653;
			float r = sqrt( ( float( sampleIndex ) + 0.5 ) / float( samplesCount ) );
			float theta = float( sampleIndex ) * goldenAngle + phi;
			return vec2( cos( theta ), sin( theta ) ) * r;
		}
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float getShadow( sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			shadowCoord.z += shadowBias;
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
				float radius = shadowRadius * texelSize.x;
				float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
				shadow = (
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 0, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 1, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 2, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 3, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 4, 5, phi ) * radius, shadowCoord.z ) )
				) * 0.2;
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#elif defined( SHADOWMAP_TYPE_VSM )
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 distribution = texture2D( shadowMap, shadowCoord.xy ).rg;
				float mean = distribution.x;
				float variance = distribution.y * distribution.y;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					float hard_shadow = step( mean, shadowCoord.z );
				#else
					float hard_shadow = step( shadowCoord.z, mean );
				#endif
				
				if ( hard_shadow == 1.0 ) {
					shadow = 1.0;
				} else {
					variance = max( variance, 0.0000001 );
					float d = shadowCoord.z - mean;
					float p_max = variance / ( variance + d * d );
					p_max = clamp( ( p_max - 0.3 ) / 0.65, 0.0, 1.0 );
					shadow = max( hard_shadow, p_max );
				}
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#else
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				float depth = texture2D( shadowMap, shadowCoord.xy ).r;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					shadow = step( depth, shadowCoord.z );
				#else
					shadow = step( shadowCoord.z, depth );
				#endif
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	#if defined( SHADOWMAP_TYPE_PCF )
	float getPointShadow( samplerCubeShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 bd3D = normalize( lightToPosition );
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			#ifdef USE_REVERSED_DEPTH_BUFFER
				float dp = ( shadowCameraNear * ( shadowCameraFar - viewSpaceZ ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
				dp -= shadowBias;
			#else
				float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
				dp += shadowBias;
			#endif
			float texelSize = shadowRadius / shadowMapSize.x;
			vec3 absDir = abs( bd3D );
			vec3 tangent = absDir.x > absDir.z ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 );
			tangent = normalize( cross( bd3D, tangent ) );
			vec3 bitangent = cross( bd3D, tangent );
			float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
			vec2 sample0 = vogelDiskSample( 0, 5, phi );
			vec2 sample1 = vogelDiskSample( 1, 5, phi );
			vec2 sample2 = vogelDiskSample( 2, 5, phi );
			vec2 sample3 = vogelDiskSample( 3, 5, phi );
			vec2 sample4 = vogelDiskSample( 4, 5, phi );
			shadow = (
				texture( shadowMap, vec4( bd3D + ( tangent * sample0.x + bitangent * sample0.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample1.x + bitangent * sample1.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample2.x + bitangent * sample2.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample3.x + bitangent * sample3.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample4.x + bitangent * sample4.y ) * texelSize, dp ) )
			) * 0.2;
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#elif defined( SHADOWMAP_TYPE_BASIC )
	float getPointShadow( samplerCube shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			float depth = textureCube( shadowMap, bd3D ).r;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				depth = 1.0 - depth;
			#endif
			shadow = step( dp, depth );
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#endif
	#endif
#endif`,uw=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,dw=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	#ifdef HAS_NORMAL
		vec3 shadowWorldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
	#else
		vec3 shadowWorldNormal = vec3( 0.0 );
	#endif
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,fw=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0 && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,hw=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,pw=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,mw=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,gw=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,xw=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,vw=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,_w=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,yw=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,Sw=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = transformNormalByInverseViewMatrix( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseContribution, material.specularColorBlended, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,Mw=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,ww=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Ew=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Tw=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,bw=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const Aw=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,Cw=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Rw=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Nw=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vWorldDirection );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Pw=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Lw=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Dw=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,Iw=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,Uw=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,Fw=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = vec4( dist, 0.0, 0.0, 1.0 );
}`,kw=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,Ow=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Bw=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,zw=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Vw=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,Gw=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Hw=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Ww=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,jw=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,Xw=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,$w=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,qw=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( normalize( normal ) * 0.5 + 0.5, diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,Yw=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Kw=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Zw=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,Qw=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
 
		outgoingLight = outgoingLight + sheenSpecularDirect + sheenSpecularIndirect;
 
 	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Jw=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,eE=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,tE=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,nE=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,iE=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,rE=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,sE=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,aE=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,Je={alphahash_fragment:A1,alphahash_pars_fragment:C1,alphamap_fragment:R1,alphamap_pars_fragment:N1,alphatest_fragment:P1,alphatest_pars_fragment:L1,aomap_fragment:D1,aomap_pars_fragment:I1,batching_pars_vertex:U1,batching_vertex:F1,begin_vertex:k1,beginnormal_vertex:O1,bsdfs:B1,iridescence_fragment:z1,bumpmap_pars_fragment:V1,clipping_planes_fragment:G1,clipping_planes_pars_fragment:H1,clipping_planes_pars_vertex:W1,clipping_planes_vertex:j1,color_fragment:X1,color_pars_fragment:$1,color_pars_vertex:q1,color_vertex:Y1,common:K1,cube_uv_reflection_fragment:Z1,defaultnormal_vertex:Q1,displacementmap_pars_vertex:J1,displacementmap_vertex:eM,emissivemap_fragment:tM,emissivemap_pars_fragment:nM,colorspace_fragment:iM,colorspace_pars_fragment:rM,envmap_fragment:sM,envmap_common_pars_fragment:aM,envmap_pars_fragment:oM,envmap_pars_vertex:lM,envmap_physical_pars_fragment:_M,envmap_vertex:cM,fog_vertex:uM,fog_pars_vertex:dM,fog_fragment:fM,fog_pars_fragment:hM,gradientmap_pars_fragment:pM,lightmap_pars_fragment:mM,lights_lambert_fragment:gM,lights_lambert_pars_fragment:xM,lights_pars_begin:vM,lights_toon_fragment:yM,lights_toon_pars_fragment:SM,lights_phong_fragment:MM,lights_phong_pars_fragment:wM,lights_physical_fragment:EM,lights_physical_pars_fragment:TM,lights_fragment_begin:bM,lights_fragment_maps:AM,lights_fragment_end:CM,lightprobes_pars_fragment:RM,logdepthbuf_fragment:NM,logdepthbuf_pars_fragment:PM,logdepthbuf_pars_vertex:LM,logdepthbuf_vertex:DM,map_fragment:IM,map_pars_fragment:UM,map_particle_fragment:FM,map_particle_pars_fragment:kM,metalnessmap_fragment:OM,metalnessmap_pars_fragment:BM,morphinstance_vertex:zM,morphcolor_vertex:VM,morphnormal_vertex:GM,morphtarget_pars_vertex:HM,morphtarget_vertex:WM,normal_fragment_begin:jM,normal_fragment_maps:XM,normal_pars_fragment:$M,normal_pars_vertex:qM,normal_vertex:YM,normalmap_pars_fragment:KM,clearcoat_normal_fragment_begin:ZM,clearcoat_normal_fragment_maps:QM,clearcoat_pars_fragment:JM,iridescence_pars_fragment:ew,opaque_fragment:tw,packing:nw,premultiplied_alpha_fragment:iw,project_vertex:rw,dithering_fragment:sw,dithering_pars_fragment:aw,roughnessmap_fragment:ow,roughnessmap_pars_fragment:lw,shadowmap_pars_fragment:cw,shadowmap_pars_vertex:uw,shadowmap_vertex:dw,shadowmask_pars_fragment:fw,skinbase_vertex:hw,skinning_pars_vertex:pw,skinning_vertex:mw,skinnormal_vertex:gw,specularmap_fragment:xw,specularmap_pars_fragment:vw,tonemapping_fragment:_w,tonemapping_pars_fragment:yw,transmission_fragment:Sw,transmission_pars_fragment:Mw,uv_pars_fragment:ww,uv_pars_vertex:Ew,uv_vertex:Tw,worldpos_vertex:bw,background_vert:Aw,background_frag:Cw,backgroundCube_vert:Rw,backgroundCube_frag:Nw,cube_vert:Pw,cube_frag:Lw,depth_vert:Dw,depth_frag:Iw,distance_vert:Uw,distance_frag:Fw,equirect_vert:kw,equirect_frag:Ow,linedashed_vert:Bw,linedashed_frag:zw,meshbasic_vert:Vw,meshbasic_frag:Gw,meshlambert_vert:Hw,meshlambert_frag:Ww,meshmatcap_vert:jw,meshmatcap_frag:Xw,meshnormal_vert:$w,meshnormal_frag:qw,meshphong_vert:Yw,meshphong_frag:Kw,meshphysical_vert:Zw,meshphysical_frag:Qw,meshtoon_vert:Jw,meshtoon_frag:eE,points_vert:tE,points_frag:nE,shadow_vert:iE,shadow_frag:rE,sprite_vert:sE,sprite_frag:aE},Se={common:{diffuse:{value:new tt(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new Ye},alphaMap:{value:null},alphaMapTransform:{value:new Ye},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new Ye}},envmap:{envMap:{value:null},envMapRotation:{value:new Ye},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new Ye}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new Ye}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new Ye},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new Ye},normalScale:{value:new st(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new Ye},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new Ye}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new Ye}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new Ye}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new tt(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null},probesSH:{value:null},probesMin:{value:new z},probesMax:{value:new z},probesResolution:{value:new z}},points:{diffuse:{value:new tt(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new Ye},alphaTest:{value:0},uvTransform:{value:new Ye}},sprite:{diffuse:{value:new tt(16777215)},opacity:{value:1},center:{value:new st(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new Ye},alphaMap:{value:null},alphaMapTransform:{value:new Ye},alphaTest:{value:0}}},oi={basic:{uniforms:nn([Se.common,Se.specularmap,Se.envmap,Se.aomap,Se.lightmap,Se.fog]),vertexShader:Je.meshbasic_vert,fragmentShader:Je.meshbasic_frag},lambert:{uniforms:nn([Se.common,Se.specularmap,Se.envmap,Se.aomap,Se.lightmap,Se.emissivemap,Se.bumpmap,Se.normalmap,Se.displacementmap,Se.fog,Se.lights,{emissive:{value:new tt(0)},envMapIntensity:{value:1}}]),vertexShader:Je.meshlambert_vert,fragmentShader:Je.meshlambert_frag},phong:{uniforms:nn([Se.common,Se.specularmap,Se.envmap,Se.aomap,Se.lightmap,Se.emissivemap,Se.bumpmap,Se.normalmap,Se.displacementmap,Se.fog,Se.lights,{emissive:{value:new tt(0)},specular:{value:new tt(1118481)},shininess:{value:30},envMapIntensity:{value:1}}]),vertexShader:Je.meshphong_vert,fragmentShader:Je.meshphong_frag},standard:{uniforms:nn([Se.common,Se.envmap,Se.aomap,Se.lightmap,Se.emissivemap,Se.bumpmap,Se.normalmap,Se.displacementmap,Se.roughnessmap,Se.metalnessmap,Se.fog,Se.lights,{emissive:{value:new tt(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:Je.meshphysical_vert,fragmentShader:Je.meshphysical_frag},toon:{uniforms:nn([Se.common,Se.aomap,Se.lightmap,Se.emissivemap,Se.bumpmap,Se.normalmap,Se.displacementmap,Se.gradientmap,Se.fog,Se.lights,{emissive:{value:new tt(0)}}]),vertexShader:Je.meshtoon_vert,fragmentShader:Je.meshtoon_frag},matcap:{uniforms:nn([Se.common,Se.bumpmap,Se.normalmap,Se.displacementmap,Se.fog,{matcap:{value:null}}]),vertexShader:Je.meshmatcap_vert,fragmentShader:Je.meshmatcap_frag},points:{uniforms:nn([Se.points,Se.fog]),vertexShader:Je.points_vert,fragmentShader:Je.points_frag},dashed:{uniforms:nn([Se.common,Se.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:Je.linedashed_vert,fragmentShader:Je.linedashed_frag},depth:{uniforms:nn([Se.common,Se.displacementmap]),vertexShader:Je.depth_vert,fragmentShader:Je.depth_frag},normal:{uniforms:nn([Se.common,Se.bumpmap,Se.normalmap,Se.displacementmap,{opacity:{value:1}}]),vertexShader:Je.meshnormal_vert,fragmentShader:Je.meshnormal_frag},sprite:{uniforms:nn([Se.sprite,Se.fog]),vertexShader:Je.sprite_vert,fragmentShader:Je.sprite_frag},background:{uniforms:{uvTransform:{value:new Ye},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:Je.background_vert,fragmentShader:Je.background_frag},backgroundCube:{uniforms:{envMap:{value:null},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new Ye}},vertexShader:Je.backgroundCube_vert,fragmentShader:Je.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:Je.cube_vert,fragmentShader:Je.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:Je.equirect_vert,fragmentShader:Je.equirect_frag},distance:{uniforms:nn([Se.common,Se.displacementmap,{referencePosition:{value:new z},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:Je.distance_vert,fragmentShader:Je.distance_frag},shadow:{uniforms:nn([Se.lights,Se.fog,{color:{value:new tt(0)},opacity:{value:1}}]),vertexShader:Je.shadow_vert,fragmentShader:Je.shadow_frag}};oi.physical={uniforms:nn([oi.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new Ye},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new Ye},clearcoatNormalScale:{value:new st(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new Ye},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new Ye},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new Ye},sheen:{value:0},sheenColor:{value:new tt(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new Ye},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new Ye},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new Ye},transmissionSamplerSize:{value:new st},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new Ye},attenuationDistance:{value:0},attenuationColor:{value:new tt(0)},specularColor:{value:new tt(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new Ye},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new Ye},anisotropyVector:{value:new st},anisotropyMap:{value:null},anisotropyMapTransform:{value:new Ye}}]),vertexShader:Je.meshphysical_vert,fragmentShader:Je.meshphysical_frag};const Zo={r:0,b:0,g:0},oE=new Lt,qx=new Ye;qx.set(-1,0,0,0,1,0,0,0,1);function lE(t,e,n,i,r,s){const a=new tt(0);let o=r===!0?0:1,c,l,h=null,f=0,u=null;function p(v){let w=v.isScene===!0?v.background:null;if(w&&w.isTexture){const M=v.backgroundBlurriness>0;w=e.get(w,M)}return w}function m(v){let w=!1;const M=p(v);M===null?x(a,o):M&&M.isColor&&(x(M,1),w=!0);const E=t.xr.getEnvironmentBlendMode();E==="additive"?n.buffers.color.setClear(0,0,0,1,s):E==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,s),(t.autoClear||w)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),t.clear(t.autoClearColor,t.autoClearDepth,t.autoClearStencil))}function y(v,w){const M=p(w);M&&(M.isCubeTexture||M.mapping===pc)?(l===void 0&&(l=new kn(new oo(1,1,1),new xi({name:"BackgroundCubeMaterial",uniforms:js(oi.backgroundCube.uniforms),vertexShader:oi.backgroundCube.vertexShader,fragmentShader:oi.backgroundCube.fragmentShader,side:mn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute("normal"),l.geometry.deleteAttribute("uv"),l.onBeforeRender=function(E,T,C){this.matrixWorld.copyPosition(C.matrixWorld)},Object.defineProperty(l.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),i.update(l)),l.material.uniforms.envMap.value=M,l.material.uniforms.backgroundBlurriness.value=w.backgroundBlurriness,l.material.uniforms.backgroundIntensity.value=w.backgroundIntensity,l.material.uniforms.backgroundRotation.value.setFromMatrix4(oE.makeRotationFromEuler(w.backgroundRotation)).transpose(),M.isCubeTexture&&M.isRenderTargetTexture===!1&&l.material.uniforms.backgroundRotation.value.premultiply(qx),l.material.toneMapped=rt.getTransfer(M.colorSpace)!==ut,(h!==M||f!==M.version||u!==t.toneMapping)&&(l.material.needsUpdate=!0,h=M,f=M.version,u=t.toneMapping),l.layers.enableAll(),v.unshift(l,l.geometry,l.material,0,0,null)):M&&M.isTexture&&(c===void 0&&(c=new kn(new gc(2,2),new xi({name:"BackgroundMaterial",uniforms:js(oi.background.uniforms),vertexShader:oi.background.vertexShader,fragmentShader:oi.background.fragmentShader,side:pr,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),c.geometry.deleteAttribute("normal"),Object.defineProperty(c.material,"map",{get:function(){return this.uniforms.t2D.value}}),i.update(c)),c.material.uniforms.t2D.value=M,c.material.uniforms.backgroundIntensity.value=w.backgroundIntensity,c.material.toneMapped=rt.getTransfer(M.colorSpace)!==ut,M.matrixAutoUpdate===!0&&M.updateMatrix(),c.material.uniforms.uvTransform.value.copy(M.matrix),(h!==M||f!==M.version||u!==t.toneMapping)&&(c.material.needsUpdate=!0,h=M,f=M.version,u=t.toneMapping),c.layers.enableAll(),v.unshift(c,c.geometry,c.material,0,0,null))}function x(v,w){v.getRGB(Zo,Wx(t)),n.buffers.color.setClear(Zo.r,Zo.g,Zo.b,w,s)}function d(){l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0),c!==void 0&&(c.geometry.dispose(),c.material.dispose(),c=void 0)}return{getClearColor:function(){return a},setClearColor:function(v,w=1){a.set(v),o=w,x(a,o)},getClearAlpha:function(){return o},setClearAlpha:function(v){o=v,x(a,o)},render:m,addToRenderList:y,dispose:d}}function cE(t,e){const n=t.getParameter(t.MAX_VERTEX_ATTRIBS),i={},r=u(null);let s=r,a=!1;function o(A,L,G,j,k){let K=!1;const B=f(A,j,G,L);s!==B&&(s=B,l(s.object)),K=p(A,j,G,k),K&&m(A,j,G,k),k!==null&&e.update(k,t.ELEMENT_ARRAY_BUFFER),(K||a)&&(a=!1,M(A,L,G,j),k!==null&&t.bindBuffer(t.ELEMENT_ARRAY_BUFFER,e.get(k).buffer))}function c(){return t.createVertexArray()}function l(A){return t.bindVertexArray(A)}function h(A){return t.deleteVertexArray(A)}function f(A,L,G,j){const k=j.wireframe===!0;let K=i[L.id];K===void 0&&(K={},i[L.id]=K);const B=A.isInstancedMesh===!0?A.id:0;let U=K[B];U===void 0&&(U={},K[B]=U);let X=U[G.id];X===void 0&&(X={},U[G.id]=X);let ee=X[k];return ee===void 0&&(ee=u(c()),X[k]=ee),ee}function u(A){const L=[],G=[],j=[];for(let k=0;k<n;k++)L[k]=0,G[k]=0,j[k]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:L,enabledAttributes:G,attributeDivisors:j,object:A,attributes:{},index:null}}function p(A,L,G,j){const k=s.attributes,K=L.attributes;let B=0;const U=G.getAttributes();for(const X in U)if(U[X].location>=0){const ie=k[X];let oe=K[X];if(oe===void 0&&(X==="instanceMatrix"&&A.instanceMatrix&&(oe=A.instanceMatrix),X==="instanceColor"&&A.instanceColor&&(oe=A.instanceColor)),ie===void 0||ie.attribute!==oe||oe&&ie.data!==oe.data)return!0;B++}return s.attributesNum!==B||s.index!==j}function m(A,L,G,j){const k={},K=L.attributes;let B=0;const U=G.getAttributes();for(const X in U)if(U[X].location>=0){let ie=K[X];ie===void 0&&(X==="instanceMatrix"&&A.instanceMatrix&&(ie=A.instanceMatrix),X==="instanceColor"&&A.instanceColor&&(ie=A.instanceColor));const oe={};oe.attribute=ie,ie&&ie.data&&(oe.data=ie.data),k[X]=oe,B++}s.attributes=k,s.attributesNum=B,s.index=j}function y(){const A=s.newAttributes;for(let L=0,G=A.length;L<G;L++)A[L]=0}function x(A){d(A,0)}function d(A,L){const G=s.newAttributes,j=s.enabledAttributes,k=s.attributeDivisors;G[A]=1,j[A]===0&&(t.enableVertexAttribArray(A),j[A]=1),k[A]!==L&&(t.vertexAttribDivisor(A,L),k[A]=L)}function v(){const A=s.newAttributes,L=s.enabledAttributes;for(let G=0,j=L.length;G<j;G++)L[G]!==A[G]&&(t.disableVertexAttribArray(G),L[G]=0)}function w(A,L,G,j,k,K,B){B===!0?t.vertexAttribIPointer(A,L,G,k,K):t.vertexAttribPointer(A,L,G,j,k,K)}function M(A,L,G,j){y();const k=j.attributes,K=G.getAttributes(),B=L.defaultAttributeValues;for(const U in K){const X=K[U];if(X.location>=0){let ee=k[U];if(ee===void 0&&(U==="instanceMatrix"&&A.instanceMatrix&&(ee=A.instanceMatrix),U==="instanceColor"&&A.instanceColor&&(ee=A.instanceColor)),ee!==void 0){const ie=ee.normalized,oe=ee.itemSize,Ve=e.get(ee);if(Ve===void 0)continue;const Oe=Ve.buffer,He=Ve.type,Z=Ve.bytesPerElement,ae=He===t.INT||He===t.UNSIGNED_INT||ee.gpuType===lh;if(ee.isInterleavedBufferAttribute){const se=ee.data,he=se.stride,Te=ee.offset;if(se.isInstancedInterleavedBuffer){for(let _e=0;_e<X.locationSize;_e++)d(X.location+_e,se.meshPerAttribute);A.isInstancedMesh!==!0&&j._maxInstanceCount===void 0&&(j._maxInstanceCount=se.meshPerAttribute*se.count)}else for(let _e=0;_e<X.locationSize;_e++)x(X.location+_e);t.bindBuffer(t.ARRAY_BUFFER,Oe);for(let _e=0;_e<X.locationSize;_e++)w(X.location+_e,oe/X.locationSize,He,ie,he*Z,(Te+oe/X.locationSize*_e)*Z,ae)}else{if(ee.isInstancedBufferAttribute){for(let se=0;se<X.locationSize;se++)d(X.location+se,ee.meshPerAttribute);A.isInstancedMesh!==!0&&j._maxInstanceCount===void 0&&(j._maxInstanceCount=ee.meshPerAttribute*ee.count)}else for(let se=0;se<X.locationSize;se++)x(X.location+se);t.bindBuffer(t.ARRAY_BUFFER,Oe);for(let se=0;se<X.locationSize;se++)w(X.location+se,oe/X.locationSize,He,ie,oe*Z,oe/X.locationSize*se*Z,ae)}}else if(B!==void 0){const ie=B[U];if(ie!==void 0)switch(ie.length){case 2:t.vertexAttrib2fv(X.location,ie);break;case 3:t.vertexAttrib3fv(X.location,ie);break;case 4:t.vertexAttrib4fv(X.location,ie);break;default:t.vertexAttrib1fv(X.location,ie)}}}}v()}function E(){R();for(const A in i){const L=i[A];for(const G in L){const j=L[G];for(const k in j){const K=j[k];for(const B in K)h(K[B].object),delete K[B];delete j[k]}}delete i[A]}}function T(A){if(i[A.id]===void 0)return;const L=i[A.id];for(const G in L){const j=L[G];for(const k in j){const K=j[k];for(const B in K)h(K[B].object),delete K[B];delete j[k]}}delete i[A.id]}function C(A){for(const L in i){const G=i[L];for(const j in G){const k=G[j];if(k[A.id]===void 0)continue;const K=k[A.id];for(const B in K)h(K[B].object),delete K[B];delete k[A.id]}}}function _(A){for(const L in i){const G=i[L],j=A.isInstancedMesh===!0?A.id:0,k=G[j];if(k!==void 0){for(const K in k){const B=k[K];for(const U in B)h(B[U].object),delete B[U];delete k[K]}delete G[j],Object.keys(G).length===0&&delete i[L]}}}function R(){P(),a=!0,s!==r&&(s=r,l(s.object))}function P(){r.geometry=null,r.program=null,r.wireframe=!1}return{setup:o,reset:R,resetDefaultState:P,dispose:E,releaseStatesOfGeometry:T,releaseStatesOfObject:_,releaseStatesOfProgram:C,initAttributes:y,enableAttribute:x,disableUnusedAttributes:v}}function uE(t,e,n){let i;function r(c){i=c}function s(c,l){t.drawArrays(i,c,l),n.update(l,i,1)}function a(c,l,h){h!==0&&(t.drawArraysInstanced(i,c,l,h),n.update(l,i,h))}function o(c,l,h){if(h===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(i,c,0,l,0,h);let u=0;for(let p=0;p<h;p++)u+=l[p];n.update(u,i,1)}this.setMode=r,this.render=s,this.renderInstances=a,this.renderMultiDraw=o}function dE(t,e,n,i){let r;function s(){if(r!==void 0)return r;if(e.has("EXT_texture_filter_anisotropic")===!0){const C=e.get("EXT_texture_filter_anisotropic");r=t.getParameter(C.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else r=0;return r}function a(C){return!(C!==qn&&i.convert(C)!==t.getParameter(t.IMPLEMENTATION_COLOR_READ_FORMAT))}function o(C){const _=C===Ui&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(C!==In&&i.convert(C)!==t.getParameter(t.IMPLEMENTATION_COLOR_READ_TYPE)&&C!==ui&&!_)}function c(C){if(C==="highp"){if(t.getShaderPrecisionFormat(t.VERTEX_SHADER,t.HIGH_FLOAT).precision>0&&t.getShaderPrecisionFormat(t.FRAGMENT_SHADER,t.HIGH_FLOAT).precision>0)return"highp";C="mediump"}return C==="mediump"&&t.getShaderPrecisionFormat(t.VERTEX_SHADER,t.MEDIUM_FLOAT).precision>0&&t.getShaderPrecisionFormat(t.FRAGMENT_SHADER,t.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let l=n.precision!==void 0?n.precision:"highp";const h=c(l);h!==l&&(We("WebGLRenderer:",l,"not supported, using",h,"instead."),l=h);const f=n.logarithmicDepthBuffer===!0,u=n.reversedDepthBuffer===!0&&e.has("EXT_clip_control");n.reversedDepthBuffer===!0&&u===!1&&We("WebGLRenderer: Unable to use reversed depth buffer due to missing EXT_clip_control extension. Fallback to default depth buffer.");const p=t.getParameter(t.MAX_TEXTURE_IMAGE_UNITS),m=t.getParameter(t.MAX_VERTEX_TEXTURE_IMAGE_UNITS),y=t.getParameter(t.MAX_TEXTURE_SIZE),x=t.getParameter(t.MAX_CUBE_MAP_TEXTURE_SIZE),d=t.getParameter(t.MAX_VERTEX_ATTRIBS),v=t.getParameter(t.MAX_VERTEX_UNIFORM_VECTORS),w=t.getParameter(t.MAX_VARYING_VECTORS),M=t.getParameter(t.MAX_FRAGMENT_UNIFORM_VECTORS),E=t.getParameter(t.MAX_SAMPLES),T=t.getParameter(t.SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:s,getMaxPrecision:c,textureFormatReadable:a,textureTypeReadable:o,precision:l,logarithmicDepthBuffer:f,reversedDepthBuffer:u,maxTextures:p,maxVertexTextures:m,maxTextureSize:y,maxCubemapSize:x,maxAttributes:d,maxVertexUniforms:v,maxVaryings:w,maxFragmentUniforms:M,maxSamples:E,samples:T}}function fE(t){const e=this;let n=null,i=0,r=!1,s=!1;const a=new br,o=new Ye,c={value:null,needsUpdate:!1};this.uniform=c,this.numPlanes=0,this.numIntersection=0,this.init=function(f,u){const p=f.length!==0||u||i!==0||r;return r=u,i=f.length,p},this.beginShadows=function(){s=!0,h(null)},this.endShadows=function(){s=!1},this.setGlobalState=function(f,u){n=h(f,u,0)},this.setState=function(f,u,p){const m=f.clippingPlanes,y=f.clipIntersection,x=f.clipShadows,d=t.get(f);if(!r||m===null||m.length===0||s&&!x)s?h(null):l();else{const v=s?0:i,w=v*4;let M=d.clippingState||null;c.value=M,M=h(m,u,w,p);for(let E=0;E!==w;++E)M[E]=n[E];d.clippingState=M,this.numIntersection=y?this.numPlanes:0,this.numPlanes+=v}};function l(){c.value!==n&&(c.value=n,c.needsUpdate=i>0),e.numPlanes=i,e.numIntersection=0}function h(f,u,p,m){const y=f!==null?f.length:0;let x=null;if(y!==0){if(x=c.value,m!==!0||x===null){const d=p+y*4,v=u.matrixWorldInverse;o.getNormalMatrix(v),(x===null||x.length<d)&&(x=new Float32Array(d));for(let w=0,M=p;w!==y;++w,M+=4)a.copy(f[w]).applyMatrix4(v,o),a.normal.toArray(x,M),x[M+3]=a.constant}c.value=x,c.needsUpdate=!0}return e.numPlanes=y,e.numIntersection=0,x}}const ir=4,Em=[.125,.215,.35,.446,.526,.582],Rr=20,hE=256,fa=new Xx,Tm=new tt;let _u=null,yu=0,Su=0,Mu=!1;const pE=new z;class bm{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._sizeLods=[],this._sigmas=[],this._lodMeshes=[],this._backgroundBox=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._blurMaterial=null,this._ggxMaterial=null}fromScene(e,n=0,i=.1,r=100,s={}){const{size:a=256,position:o=pE}=s;_u=this._renderer.getRenderTarget(),yu=this._renderer.getActiveCubeFace(),Su=this._renderer.getActiveMipmapLevel(),Mu=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(a);const c=this._allocateTargets();return c.depthBuffer=!0,this._sceneToCubeUV(e,i,r,c,o),n>0&&this._blur(c,0,0,n),this._applyPMREM(c),this._cleanup(c),c}fromEquirectangular(e,n=null){return this._fromTexture(e,n)}fromCubemap(e,n=null){return this._fromTexture(e,n)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=Rm(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Cm(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose(),this._backgroundBox!==null&&(this._backgroundBox.geometry.dispose(),this._backgroundBox.material.dispose())}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._ggxMaterial!==null&&this._ggxMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodMeshes.length;e++)this._lodMeshes[e].geometry.dispose()}_cleanup(e){this._renderer.setRenderTarget(_u,yu,Su),this._renderer.xr.enabled=Mu,e.scissorTest=!1,ds(e,0,0,e.width,e.height)}_fromTexture(e,n){e.mapping===Gr||e.mapping===Hs?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),_u=this._renderer.getRenderTarget(),yu=this._renderer.getActiveCubeFace(),Su=this._renderer.getActiveMipmapLevel(),Mu=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const i=n||this._allocateTargets();return this._textureToCubeUV(e,i),this._applyPMREM(i),this._cleanup(i),i}_allocateTargets(){const e=3*Math.max(this._cubeSize,112),n=4*this._cubeSize,i={magFilter:Jt,minFilter:Jt,generateMipmaps:!1,type:Ui,format:qn,colorSpace:jl,depthBuffer:!1},r=Am(e,n,i);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==n){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=Am(e,n,i);const{_lodMax:s}=this;({lodMeshes:this._lodMeshes,sizeLods:this._sizeLods,sigmas:this._sigmas}=mE(s)),this._blurMaterial=xE(s,e,n),this._ggxMaterial=gE(s,e,n)}return r}_compileMaterial(e){const n=new kn(new on,e);this._renderer.compile(n,fa)}_sceneToCubeUV(e,n,i,r,s){const c=new Dn(90,1,n,i),l=[1,-1,1,1,1,1],h=[1,1,1,-1,-1,-1],f=this._renderer,u=f.autoClear,p=f.toneMapping;f.getClearColor(Tm),f.toneMapping=pi,f.autoClear=!1,f.state.buffers.depth.getReversed()&&(f.setRenderTarget(r),f.clearDepth(),f.setRenderTarget(null)),this._backgroundBox===null&&(this._backgroundBox=new kn(new oo,new La({name:"PMREM.Background",side:mn,depthWrite:!1,depthTest:!1})));const y=this._backgroundBox,x=y.material;let d=!1;const v=e.background;v?v.isColor&&(x.color.copy(v),e.background=null,d=!0):(x.color.copy(Tm),d=!0);for(let w=0;w<6;w++){const M=w%3;M===0?(c.up.set(0,l[w],0),c.position.set(s.x,s.y,s.z),c.lookAt(s.x+h[w],s.y,s.z)):M===1?(c.up.set(0,0,l[w]),c.position.set(s.x,s.y,s.z),c.lookAt(s.x,s.y+h[w],s.z)):(c.up.set(0,l[w],0),c.position.set(s.x,s.y,s.z),c.lookAt(s.x,s.y,s.z+h[w]));const E=this._cubeSize;ds(r,M*E,w>2?E:0,E,E),f.setRenderTarget(r),d&&f.render(y,c),f.render(e,c)}f.toneMapping=p,f.autoClear=u,e.background=v}_textureToCubeUV(e,n){const i=this._renderer,r=e.mapping===Gr||e.mapping===Hs;r?(this._cubemapMaterial===null&&(this._cubemapMaterial=Rm()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=Cm());const s=r?this._cubemapMaterial:this._equirectMaterial,a=this._lodMeshes[0];a.material=s;const o=s.uniforms;o.envMap.value=e;const c=this._cubeSize;ds(n,0,0,3*c,2*c),i.setRenderTarget(n),i.render(a,fa)}_applyPMREM(e){const n=this._renderer,i=n.autoClear;n.autoClear=!1;const r=this._lodMeshes.length;for(let s=1;s<r;s++)this._applyGGXFilter(e,s-1,s);n.autoClear=i}_applyGGXFilter(e,n,i){const r=this._renderer,s=this._pingPongRenderTarget,a=this._ggxMaterial,o=this._lodMeshes[i];o.material=a;const c=a.uniforms,l=i/(this._lodMeshes.length-1),h=n/(this._lodMeshes.length-1),f=Math.sqrt(l*l-h*h),u=0+l*1.25,p=f*u,{_lodMax:m}=this,y=this._sizeLods[i],x=3*y*(i>m-ir?i-m+ir:0),d=4*(this._cubeSize-y);c.envMap.value=e.texture,c.roughness.value=p,c.mipInt.value=m-n,ds(s,x,d,3*y,2*y),r.setRenderTarget(s),r.render(o,fa),c.envMap.value=s.texture,c.roughness.value=0,c.mipInt.value=m-i,ds(e,x,d,3*y,2*y),r.setRenderTarget(e),r.render(o,fa)}_blur(e,n,i,r,s){const a=this._pingPongRenderTarget;this._halfBlur(e,a,n,i,r,"latitudinal",s),this._halfBlur(a,e,i,i,r,"longitudinal",s)}_halfBlur(e,n,i,r,s,a,o){const c=this._renderer,l=this._blurMaterial;a!=="latitudinal"&&a!=="longitudinal"&&lt("blur direction must be either latitudinal or longitudinal!");const h=3,f=this._lodMeshes[r];f.material=l;const u=l.uniforms,p=this._sizeLods[i]-1,m=isFinite(s)?Math.PI/(2*p):2*Math.PI/(2*Rr-1),y=s/m,x=isFinite(s)?1+Math.floor(h*y):Rr;x>Rr&&We(`sigmaRadians, ${s}, is too large and will clip, as it requested ${x} samples when the maximum is set to ${Rr}`);const d=[];let v=0;for(let C=0;C<Rr;++C){const _=C/y,R=Math.exp(-_*_/2);d.push(R),C===0?v+=R:C<x&&(v+=2*R)}for(let C=0;C<d.length;C++)d[C]=d[C]/v;u.envMap.value=e.texture,u.samples.value=x,u.weights.value=d,u.latitudinal.value=a==="latitudinal",o&&(u.poleAxis.value=o);const{_lodMax:w}=this;u.dTheta.value=m,u.mipInt.value=w-i;const M=this._sizeLods[r],E=3*M*(r>w-ir?r-w+ir:0),T=4*(this._cubeSize-M);ds(n,E,T,3*M,2*M),c.setRenderTarget(n),c.render(f,fa)}}function mE(t){const e=[],n=[],i=[];let r=t;const s=t-ir+1+Em.length;for(let a=0;a<s;a++){const o=Math.pow(2,r);e.push(o);let c=1/o;a>t-ir?c=Em[a-t+ir-1]:a===0&&(c=0),n.push(c);const l=1/(o-2),h=-l,f=1+l,u=[h,h,f,h,f,f,h,h,f,f,h,f],p=6,m=6,y=3,x=2,d=1,v=new Float32Array(y*m*p),w=new Float32Array(x*m*p),M=new Float32Array(d*m*p);for(let T=0;T<p;T++){const C=T%3*2/3-1,_=T>2?0:-1,R=[C,_,0,C+2/3,_,0,C+2/3,_+1,0,C,_,0,C+2/3,_+1,0,C,_+1,0];v.set(R,y*m*T),w.set(u,x*m*T);const P=[T,T,T,T,T,T];M.set(P,d*m*T)}const E=new on;E.setAttribute("position",new wn(v,y)),E.setAttribute("uv",new wn(w,x)),E.setAttribute("faceIndex",new wn(M,d)),i.push(new kn(E,null)),r>ir&&r--}return{lodMeshes:i,sizeLods:e,sigmas:n}}function Am(t,e,n){const i=new mi(t,e,n);return i.texture.mapping=pc,i.texture.name="PMREM.cubeUv",i.scissorTest=!0,i}function ds(t,e,n,i,r){t.viewport.set(e,n,i,r),t.scissor.set(e,n,i,r)}function gE(t,e,n){return new xi({name:"PMREMGGXConvolution",defines:{GGX_SAMPLES:hE,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/n,CUBEUV_MAX_MIP:`${t}.0`},uniforms:{envMap:{value:null},roughness:{value:0},mipInt:{value:0}},vertexShader:xc(),fragmentShader:`

			precision highp float;
			precision highp int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform float roughness;
			uniform float mipInt;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			#define PI 3.14159265359

			// Van der Corput radical inverse
			float radicalInverse_VdC(uint bits) {
				bits = (bits << 16u) | (bits >> 16u);
				bits = ((bits & 0x55555555u) << 1u) | ((bits & 0xAAAAAAAAu) >> 1u);
				bits = ((bits & 0x33333333u) << 2u) | ((bits & 0xCCCCCCCCu) >> 2u);
				bits = ((bits & 0x0F0F0F0Fu) << 4u) | ((bits & 0xF0F0F0F0u) >> 4u);
				bits = ((bits & 0x00FF00FFu) << 8u) | ((bits & 0xFF00FF00u) >> 8u);
				return float(bits) * 2.3283064365386963e-10; // / 0x100000000
			}

			// Hammersley sequence
			vec2 hammersley(uint i, uint N) {
				return vec2(float(i) / float(N), radicalInverse_VdC(i));
			}

			// GGX VNDF importance sampling (Eric Heitz 2018)
			// "Sampling the GGX Distribution of Visible Normals"
			// https://jcgt.org/published/0007/04/01/
			vec3 importanceSampleGGX_VNDF(vec2 Xi, vec3 V, float roughness) {
				float alpha = roughness * roughness;

				// Section 4.1: Orthonormal basis
				vec3 T1 = vec3(1.0, 0.0, 0.0);
				vec3 T2 = cross(V, T1);

				// Section 4.2: Parameterization of projected area
				float r = sqrt(Xi.x);
				float phi = 2.0 * PI * Xi.y;
				float t1 = r * cos(phi);
				float t2 = r * sin(phi);
				float s = 0.5 * (1.0 + V.z);
				t2 = (1.0 - s) * sqrt(1.0 - t1 * t1) + s * t2;

				// Section 4.3: Reprojection onto hemisphere
				vec3 Nh = t1 * T1 + t2 * T2 + sqrt(max(0.0, 1.0 - t1 * t1 - t2 * t2)) * V;

				// Section 3.4: Transform back to ellipsoid configuration
				return normalize(vec3(alpha * Nh.x, alpha * Nh.y, max(0.0, Nh.z)));
			}

			void main() {
				vec3 N = normalize(vOutputDirection);
				vec3 V = N; // Assume view direction equals normal for pre-filtering

				vec3 prefilteredColor = vec3(0.0);
				float totalWeight = 0.0;

				// For very low roughness, just sample the environment directly
				if (roughness < 0.001) {
					gl_FragColor = vec4(bilinearCubeUV(envMap, N, mipInt), 1.0);
					return;
				}

				// Tangent space basis for VNDF sampling
				vec3 up = abs(N.z) < 0.999 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
				vec3 tangent = normalize(cross(up, N));
				vec3 bitangent = cross(N, tangent);

				for(uint i = 0u; i < uint(GGX_SAMPLES); i++) {
					vec2 Xi = hammersley(i, uint(GGX_SAMPLES));

					// For PMREM, V = N, so in tangent space V is always (0, 0, 1)
					vec3 H_tangent = importanceSampleGGX_VNDF(Xi, vec3(0.0, 0.0, 1.0), roughness);

					// Transform H back to world space
					vec3 H = normalize(tangent * H_tangent.x + bitangent * H_tangent.y + N * H_tangent.z);
					vec3 L = normalize(2.0 * dot(V, H) * H - V);

					float NdotL = max(dot(N, L), 0.0);

					if(NdotL > 0.0) {
						// Sample environment at fixed mip level
						// VNDF importance sampling handles the distribution filtering
						vec3 sampleColor = bilinearCubeUV(envMap, L, mipInt);

						// Weight by NdotL for the split-sum approximation
						// VNDF PDF naturally accounts for the visible microfacet distribution
						prefilteredColor += sampleColor * NdotL;
						totalWeight += NdotL;
					}
				}

				if (totalWeight > 0.0) {
					prefilteredColor = prefilteredColor / totalWeight;
				}

				gl_FragColor = vec4(prefilteredColor, 1.0);
			}
		`,blending:Ri,depthTest:!1,depthWrite:!1})}function xE(t,e,n){const i=new Float32Array(Rr),r=new z(0,1,0);return new xi({name:"SphericalGaussianBlur",defines:{n:Rr,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/n,CUBEUV_MAX_MIP:`${t}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:i},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:r}},vertexShader:xc(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:Ri,depthTest:!1,depthWrite:!1})}function Cm(){return new xi({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:xc(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:Ri,depthTest:!1,depthWrite:!1})}function Rm(){return new xi({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:xc(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:Ri,depthTest:!1,depthWrite:!1})}function xc(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}class Yx extends mi{constructor(e=1,n={}){super(e,e,n),this.isWebGLCubeRenderTarget=!0;const i={width:e,height:e,depth:1},r=[i,i,i,i,i,i];this.texture=new Gx(r),this._setTextureOptions(n),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(e,n){this.texture.type=n.type,this.texture.colorSpace=n.colorSpace,this.texture.generateMipmaps=n.generateMipmaps,this.texture.minFilter=n.minFilter,this.texture.magFilter=n.magFilter;const i={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},r=new oo(5,5,5),s=new xi({name:"CubemapFromEquirect",uniforms:js(i.uniforms),vertexShader:i.vertexShader,fragmentShader:i.fragmentShader,side:mn,blending:Ri});s.uniforms.tEquirect.value=n;const a=new kn(r,s),o=n.minFilter;return n.minFilter===Dr&&(n.minFilter=Jt),new M1(1,10,this).update(e,a),n.minFilter=o,a.geometry.dispose(),a.material.dispose(),this}clear(e,n=!0,i=!0,r=!0){const s=e.getRenderTarget();for(let a=0;a<6;a++)e.setRenderTarget(this,a),e.clear(n,i,r);e.setRenderTarget(s)}}function vE(t){let e=new WeakMap,n=new WeakMap,i=null;function r(u,p=!1){return u==null?null:p?a(u):s(u)}function s(u){if(u&&u.isTexture){const p=u.mapping;if(p===$c||p===qc)if(e.has(u)){const m=e.get(u).texture;return o(m,u.mapping)}else{const m=u.image;if(m&&m.height>0){const y=new Yx(m.height);return y.fromEquirectangularTexture(t,u),e.set(u,y),u.addEventListener("dispose",l),o(y.texture,u.mapping)}else return null}}return u}function a(u){if(u&&u.isTexture){const p=u.mapping,m=p===$c||p===qc,y=p===Gr||p===Hs;if(m||y){let x=n.get(u);const d=x!==void 0?x.texture.pmremVersion:0;if(u.isRenderTargetTexture&&u.pmremVersion!==d)return i===null&&(i=new bm(t)),x=m?i.fromEquirectangular(u,x):i.fromCubemap(u,x),x.texture.pmremVersion=u.pmremVersion,n.set(u,x),x.texture;if(x!==void 0)return x.texture;{const v=u.image;return m&&v&&v.height>0||y&&v&&c(v)?(i===null&&(i=new bm(t)),x=m?i.fromEquirectangular(u):i.fromCubemap(u),x.texture.pmremVersion=u.pmremVersion,n.set(u,x),u.addEventListener("dispose",h),x.texture):null}}}return u}function o(u,p){return p===$c?u.mapping=Gr:p===qc&&(u.mapping=Hs),u}function c(u){let p=0;const m=6;for(let y=0;y<m;y++)u[y]!==void 0&&p++;return p===m}function l(u){const p=u.target;p.removeEventListener("dispose",l);const m=e.get(p);m!==void 0&&(e.delete(p),m.dispose())}function h(u){const p=u.target;p.removeEventListener("dispose",h);const m=n.get(p);m!==void 0&&(n.delete(p),m.dispose())}function f(){e=new WeakMap,n=new WeakMap,i!==null&&(i.dispose(),i=null)}return{get:r,dispose:f}}function _E(t){const e={};function n(i){if(e[i]!==void 0)return e[i];const r=t.getExtension(i);return e[i]=r,r}return{has:function(i){return n(i)!==null},init:function(){n("EXT_color_buffer_float"),n("WEBGL_clip_cull_distance"),n("OES_texture_float_linear"),n("EXT_color_buffer_half_float"),n("WEBGL_multisampled_render_to_texture"),n("WEBGL_render_shared_exponent")},get:function(i){const r=n(i);return r===null&&Ds("WebGLRenderer: "+i+" extension not supported."),r}}}function yE(t,e,n,i){const r={},s=new WeakMap;function a(f){const u=f.target;u.index!==null&&e.remove(u.index);for(const m in u.attributes)e.remove(u.attributes[m]);u.removeEventListener("dispose",a),delete r[u.id];const p=s.get(u);p&&(e.remove(p),s.delete(u)),i.releaseStatesOfGeometry(u),u.isInstancedBufferGeometry===!0&&delete u._maxInstanceCount,n.memory.geometries--}function o(f,u){return r[u.id]===!0||(u.addEventListener("dispose",a),r[u.id]=!0,n.memory.geometries++),u}function c(f){const u=f.attributes;for(const p in u)e.update(u[p],t.ARRAY_BUFFER)}function l(f){const u=[],p=f.index,m=f.attributes.position;let y=0;if(m===void 0)return;if(p!==null){const v=p.array;y=p.version;for(let w=0,M=v.length;w<M;w+=3){const E=v[w+0],T=v[w+1],C=v[w+2];u.push(E,T,T,C,C,E)}}else{const v=m.array;y=m.version;for(let w=0,M=v.length/3-1;w<M;w+=3){const E=w+0,T=w+1,C=w+2;u.push(E,T,T,C,C,E)}}const x=new(m.count>=65535?Bx:Ox)(u,1);x.version=y;const d=s.get(f);d&&e.remove(d),s.set(f,x)}function h(f){const u=s.get(f);if(u){const p=f.index;p!==null&&u.version<p.version&&l(f)}else l(f);return s.get(f)}return{get:o,update:c,getWireframeAttribute:h}}function SE(t,e,n){let i;function r(f){i=f}let s,a;function o(f){s=f.type,a=f.bytesPerElement}function c(f,u){t.drawElements(i,u,s,f*a),n.update(u,i,1)}function l(f,u,p){p!==0&&(t.drawElementsInstanced(i,u,s,f*a,p),n.update(u,i,p))}function h(f,u,p){if(p===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(i,u,0,s,f,0,p);let y=0;for(let x=0;x<p;x++)y+=u[x];n.update(y,i,1)}this.setMode=r,this.setIndex=o,this.render=c,this.renderInstances=l,this.renderMultiDraw=h}function ME(t){const e={geometries:0,textures:0},n={frame:0,calls:0,triangles:0,points:0,lines:0};function i(s,a,o){switch(n.calls++,a){case t.TRIANGLES:n.triangles+=o*(s/3);break;case t.LINES:n.lines+=o*(s/2);break;case t.LINE_STRIP:n.lines+=o*(s-1);break;case t.LINE_LOOP:n.lines+=o*s;break;case t.POINTS:n.points+=o*s;break;default:lt("WebGLInfo: Unknown draw mode:",a);break}}function r(){n.calls=0,n.triangles=0,n.points=0,n.lines=0}return{memory:e,render:n,programs:null,autoReset:!0,reset:r,update:i}}function wE(t,e,n){const i=new WeakMap,r=new Ct;function s(a,o,c){const l=a.morphTargetInfluences,h=o.morphAttributes.position||o.morphAttributes.normal||o.morphAttributes.color,f=h!==void 0?h.length:0;let u=i.get(o);if(u===void 0||u.count!==f){let P=function(){_.dispose(),i.delete(o),o.removeEventListener("dispose",P)};var p=P;u!==void 0&&u.texture.dispose();const m=o.morphAttributes.position!==void 0,y=o.morphAttributes.normal!==void 0,x=o.morphAttributes.color!==void 0,d=o.morphAttributes.position||[],v=o.morphAttributes.normal||[],w=o.morphAttributes.color||[];let M=0;m===!0&&(M=1),y===!0&&(M=2),x===!0&&(M=3);let E=o.attributes.position.count*M,T=1;E>e.maxTextureSize&&(T=Math.ceil(E/e.maxTextureSize),E=e.maxTextureSize);const C=new Float32Array(E*T*4*f),_=new Ux(C,E,T,f);_.type=ui,_.needsUpdate=!0;const R=M*4;for(let A=0;A<f;A++){const L=d[A],G=v[A],j=w[A],k=E*T*4*A;for(let K=0;K<L.count;K++){const B=K*R;m===!0&&(r.fromBufferAttribute(L,K),C[k+B+0]=r.x,C[k+B+1]=r.y,C[k+B+2]=r.z,C[k+B+3]=0),y===!0&&(r.fromBufferAttribute(G,K),C[k+B+4]=r.x,C[k+B+5]=r.y,C[k+B+6]=r.z,C[k+B+7]=0),x===!0&&(r.fromBufferAttribute(j,K),C[k+B+8]=r.x,C[k+B+9]=r.y,C[k+B+10]=r.z,C[k+B+11]=j.itemSize===4?r.w:1)}}u={count:f,texture:_,size:new st(E,T)},i.set(o,u),o.addEventListener("dispose",P)}if(a.isInstancedMesh===!0&&a.morphTexture!==null)c.getUniforms().setValue(t,"morphTexture",a.morphTexture,n);else{let m=0;for(let x=0;x<l.length;x++)m+=l[x];const y=o.morphTargetsRelative?1:1-m;c.getUniforms().setValue(t,"morphTargetBaseInfluence",y),c.getUniforms().setValue(t,"morphTargetInfluences",l)}c.getUniforms().setValue(t,"morphTargetsTexture",u.texture,n),c.getUniforms().setValue(t,"morphTargetsTextureSize",u.size)}return{update:s}}function EE(t,e,n,i,r){let s=new WeakMap;function a(l){const h=r.render.frame,f=l.geometry,u=e.get(l,f);if(s.get(u)!==h&&(e.update(u),s.set(u,h)),l.isInstancedMesh&&(l.hasEventListener("dispose",c)===!1&&l.addEventListener("dispose",c),s.get(l)!==h&&(n.update(l.instanceMatrix,t.ARRAY_BUFFER),l.instanceColor!==null&&n.update(l.instanceColor,t.ARRAY_BUFFER),s.set(l,h))),l.isSkinnedMesh){const p=l.skeleton;s.get(p)!==h&&(p.update(),s.set(p,h))}return u}function o(){s=new WeakMap}function c(l){const h=l.target;h.removeEventListener("dispose",c),i.releaseStatesOfObject(h),n.remove(h.instanceMatrix),h.instanceColor!==null&&n.remove(h.instanceColor)}return{update:a,dispose:o}}const TE={[_x]:"LINEAR_TONE_MAPPING",[yx]:"REINHARD_TONE_MAPPING",[Sx]:"CINEON_TONE_MAPPING",[Mx]:"ACES_FILMIC_TONE_MAPPING",[Ex]:"AGX_TONE_MAPPING",[Tx]:"NEUTRAL_TONE_MAPPING",[wx]:"CUSTOM_TONE_MAPPING"};function bE(t,e,n,i,r,s){const a=new mi(e,n,{type:t,depthBuffer:r,stencilBuffer:s,samples:i?4:0,depthTexture:r?new Ws(e,n):void 0}),o=new mi(e,n,{type:Ui,depthBuffer:!1,stencilBuffer:!1}),c=new on;c.setAttribute("position",new Gt([-1,3,0,-1,-1,0,3,-1,0],3)),c.setAttribute("uv",new Gt([0,2,0,0,2,0],2));const l=new _1({uniforms:{tDiffuse:{value:null}},vertexShader:`
			precision highp float;

			uniform mat4 modelViewMatrix;
			uniform mat4 projectionMatrix;

			attribute vec3 position;
			attribute vec2 uv;

			varying vec2 vUv;

			void main() {
				vUv = uv;
				gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
			}`,fragmentShader:`
			precision highp float;

			uniform sampler2D tDiffuse;

			varying vec2 vUv;

			#include <tonemapping_pars_fragment>
			#include <colorspace_pars_fragment>

			void main() {
				gl_FragColor = texture2D( tDiffuse, vUv );

				#ifdef LINEAR_TONE_MAPPING
					gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );
				#elif defined( REINHARD_TONE_MAPPING )
					gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );
				#elif defined( CINEON_TONE_MAPPING )
					gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );
				#elif defined( ACES_FILMIC_TONE_MAPPING )
					gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );
				#elif defined( AGX_TONE_MAPPING )
					gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );
				#elif defined( NEUTRAL_TONE_MAPPING )
					gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );
				#elif defined( CUSTOM_TONE_MAPPING )
					gl_FragColor.rgb = CustomToneMapping( gl_FragColor.rgb );
				#endif

				#ifdef SRGB_TRANSFER
					gl_FragColor = sRGBTransferOETF( gl_FragColor );
				#endif
			}`,depthTest:!1,depthWrite:!1}),h=new kn(c,l),f=new Xx(-1,1,1,-1,0,1);let u=null,p=null,m=!1,y,x=null,d=[],v=!1;this.setSize=function(w,M){a.setSize(w,M),o.setSize(w,M);for(let E=0;E<d.length;E++){const T=d[E];T.setSize&&T.setSize(w,M)}},this.setEffects=function(w){d=w,v=d.length>0&&d[0].isRenderPass===!0;const M=a.width,E=a.height;for(let T=0;T<d.length;T++){const C=d[T];C.setSize&&C.setSize(M,E)}},this.begin=function(w,M){if(m||w.toneMapping===pi&&d.length===0)return!1;if(x=M,M!==null){const E=M.width,T=M.height;(a.width!==E||a.height!==T)&&this.setSize(E,T)}return v===!1&&w.setRenderTarget(a),y=w.toneMapping,w.toneMapping=pi,!0},this.hasRenderPass=function(){return v},this.end=function(w,M){w.toneMapping=y,m=!0;let E=a,T=o;for(let C=0;C<d.length;C++){const _=d[C];if(_.enabled!==!1&&(_.render(w,T,E,M),_.needsSwap!==!1)){const R=E;E=T,T=R}}if(u!==w.outputColorSpace||p!==w.toneMapping){u=w.outputColorSpace,p=w.toneMapping,l.defines={},rt.getTransfer(u)===ut&&(l.defines.SRGB_TRANSFER="");const C=TE[p];C&&(l.defines[C]=""),l.needsUpdate=!0}l.uniforms.tDiffuse.value=E.texture,w.setRenderTarget(x),w.render(h,f),x=null,m=!1},this.isCompositing=function(){return m},this.dispose=function(){a.depthTexture&&a.depthTexture.dispose(),a.dispose(),o.dispose(),c.dispose(),l.dispose()}}const Kx=new an,lf=new Ws(1,1),Zx=new Ux,Qx=new KS,Jx=new Gx,Nm=[],Pm=[],Lm=new Float32Array(16),Dm=new Float32Array(9),Im=new Float32Array(4);function Js(t,e,n){const i=t[0];if(i<=0||i>0)return t;const r=e*n;let s=Nm[r];if(s===void 0&&(s=new Float32Array(r),Nm[r]=s),e!==0){i.toArray(s,0);for(let a=1,o=0;a!==e;++a)o+=n,t[a].toArray(s,o)}return s}function kt(t,e){if(t.length!==e.length)return!1;for(let n=0,i=t.length;n<i;n++)if(t[n]!==e[n])return!1;return!0}function Ot(t,e){for(let n=0,i=e.length;n<i;n++)t[n]=e[n]}function vc(t,e){let n=Pm[e];n===void 0&&(n=new Int32Array(e),Pm[e]=n);for(let i=0;i!==e;++i)n[i]=t.allocateTextureUnit();return n}function AE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1f(this.addr,e),n[0]=e)}function CE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2f(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(kt(n,e))return;t.uniform2fv(this.addr,e),Ot(n,e)}}function RE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3f(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else if(e.r!==void 0)(n[0]!==e.r||n[1]!==e.g||n[2]!==e.b)&&(t.uniform3f(this.addr,e.r,e.g,e.b),n[0]=e.r,n[1]=e.g,n[2]=e.b);else{if(kt(n,e))return;t.uniform3fv(this.addr,e),Ot(n,e)}}function NE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4f(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(kt(n,e))return;t.uniform4fv(this.addr,e),Ot(n,e)}}function PE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(kt(n,e))return;t.uniformMatrix2fv(this.addr,!1,e),Ot(n,e)}else{if(kt(n,i))return;Im.set(i),t.uniformMatrix2fv(this.addr,!1,Im),Ot(n,i)}}function LE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(kt(n,e))return;t.uniformMatrix3fv(this.addr,!1,e),Ot(n,e)}else{if(kt(n,i))return;Dm.set(i),t.uniformMatrix3fv(this.addr,!1,Dm),Ot(n,i)}}function DE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(kt(n,e))return;t.uniformMatrix4fv(this.addr,!1,e),Ot(n,e)}else{if(kt(n,i))return;Lm.set(i),t.uniformMatrix4fv(this.addr,!1,Lm),Ot(n,i)}}function IE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1i(this.addr,e),n[0]=e)}function UE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2i(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(kt(n,e))return;t.uniform2iv(this.addr,e),Ot(n,e)}}function FE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3i(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else{if(kt(n,e))return;t.uniform3iv(this.addr,e),Ot(n,e)}}function kE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4i(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(kt(n,e))return;t.uniform4iv(this.addr,e),Ot(n,e)}}function OE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1ui(this.addr,e),n[0]=e)}function BE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2ui(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(kt(n,e))return;t.uniform2uiv(this.addr,e),Ot(n,e)}}function zE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3ui(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else{if(kt(n,e))return;t.uniform3uiv(this.addr,e),Ot(n,e)}}function VE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4ui(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(kt(n,e))return;t.uniform4uiv(this.addr,e),Ot(n,e)}}function GE(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r);let s;this.type===t.SAMPLER_2D_SHADOW?(lf.compareFunction=n.isReversedDepthBuffer()?mh:ph,s=lf):s=Kx,n.setTexture2D(e||s,r)}function HE(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r),n.setTexture3D(e||Qx,r)}function WE(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r),n.setTextureCube(e||Jx,r)}function jE(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r),n.setTexture2DArray(e||Zx,r)}function XE(t){switch(t){case 5126:return AE;case 35664:return CE;case 35665:return RE;case 35666:return NE;case 35674:return PE;case 35675:return LE;case 35676:return DE;case 5124:case 35670:return IE;case 35667:case 35671:return UE;case 35668:case 35672:return FE;case 35669:case 35673:return kE;case 5125:return OE;case 36294:return BE;case 36295:return zE;case 36296:return VE;case 35678:case 36198:case 36298:case 36306:case 35682:return GE;case 35679:case 36299:case 36307:return HE;case 35680:case 36300:case 36308:case 36293:return WE;case 36289:case 36303:case 36311:case 36292:return jE}}function $E(t,e){t.uniform1fv(this.addr,e)}function qE(t,e){const n=Js(e,this.size,2);t.uniform2fv(this.addr,n)}function YE(t,e){const n=Js(e,this.size,3);t.uniform3fv(this.addr,n)}function KE(t,e){const n=Js(e,this.size,4);t.uniform4fv(this.addr,n)}function ZE(t,e){const n=Js(e,this.size,4);t.uniformMatrix2fv(this.addr,!1,n)}function QE(t,e){const n=Js(e,this.size,9);t.uniformMatrix3fv(this.addr,!1,n)}function JE(t,e){const n=Js(e,this.size,16);t.uniformMatrix4fv(this.addr,!1,n)}function eT(t,e){t.uniform1iv(this.addr,e)}function tT(t,e){t.uniform2iv(this.addr,e)}function nT(t,e){t.uniform3iv(this.addr,e)}function iT(t,e){t.uniform4iv(this.addr,e)}function rT(t,e){t.uniform1uiv(this.addr,e)}function sT(t,e){t.uniform2uiv(this.addr,e)}function aT(t,e){t.uniform3uiv(this.addr,e)}function oT(t,e){t.uniform4uiv(this.addr,e)}function lT(t,e,n){const i=this.cache,r=e.length,s=vc(n,r);kt(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));let a;this.type===t.SAMPLER_2D_SHADOW?a=lf:a=Kx;for(let o=0;o!==r;++o)n.setTexture2D(e[o]||a,s[o])}function cT(t,e,n){const i=this.cache,r=e.length,s=vc(n,r);kt(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));for(let a=0;a!==r;++a)n.setTexture3D(e[a]||Qx,s[a])}function uT(t,e,n){const i=this.cache,r=e.length,s=vc(n,r);kt(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));for(let a=0;a!==r;++a)n.setTextureCube(e[a]||Jx,s[a])}function dT(t,e,n){const i=this.cache,r=e.length,s=vc(n,r);kt(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));for(let a=0;a!==r;++a)n.setTexture2DArray(e[a]||Zx,s[a])}function fT(t){switch(t){case 5126:return $E;case 35664:return qE;case 35665:return YE;case 35666:return KE;case 35674:return ZE;case 35675:return QE;case 35676:return JE;case 5124:case 35670:return eT;case 35667:case 35671:return tT;case 35668:case 35672:return nT;case 35669:case 35673:return iT;case 5125:return rT;case 36294:return sT;case 36295:return aT;case 36296:return oT;case 35678:case 36198:case 36298:case 36306:case 35682:return lT;case 35679:case 36299:case 36307:return cT;case 35680:case 36300:case 36308:case 36293:return uT;case 36289:case 36303:case 36311:case 36292:return dT}}class hT{constructor(e,n,i){this.id=e,this.addr=i,this.cache=[],this.type=n.type,this.setValue=XE(n.type)}}class pT{constructor(e,n,i){this.id=e,this.addr=i,this.cache=[],this.type=n.type,this.size=n.size,this.setValue=fT(n.type)}}class mT{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,n,i){const r=this.seq;for(let s=0,a=r.length;s!==a;++s){const o=r[s];o.setValue(e,n[o.id],i)}}}const wu=/(\w+)(\])?(\[|\.)?/g;function Um(t,e){t.seq.push(e),t.map[e.id]=e}function gT(t,e,n){const i=t.name,r=i.length;for(wu.lastIndex=0;;){const s=wu.exec(i),a=wu.lastIndex;let o=s[1];const c=s[2]==="]",l=s[3];if(c&&(o=o|0),l===void 0||l==="["&&a+2===r){Um(n,l===void 0?new hT(o,t,e):new pT(o,t,e));break}else{let f=n.map[o];f===void 0&&(f=new mT(o),Um(n,f)),n=f}}}class xl{constructor(e,n){this.seq=[],this.map={};const i=e.getProgramParameter(n,e.ACTIVE_UNIFORMS);for(let a=0;a<i;++a){const o=e.getActiveUniform(n,a),c=e.getUniformLocation(n,o.name);gT(o,c,this)}const r=[],s=[];for(const a of this.seq)a.type===e.SAMPLER_2D_SHADOW||a.type===e.SAMPLER_CUBE_SHADOW||a.type===e.SAMPLER_2D_ARRAY_SHADOW?r.push(a):s.push(a);r.length>0&&(this.seq=r.concat(s))}setValue(e,n,i,r){const s=this.map[n];s!==void 0&&s.setValue(e,i,r)}setOptional(e,n,i){const r=n[i];r!==void 0&&this.setValue(e,i,r)}static upload(e,n,i,r){for(let s=0,a=n.length;s!==a;++s){const o=n[s],c=i[o.id];c.needsUpdate!==!1&&o.setValue(e,c.value,r)}}static seqWithValue(e,n){const i=[];for(let r=0,s=e.length;r!==s;++r){const a=e[r];a.id in n&&i.push(a)}return i}}function Fm(t,e,n){const i=t.createShader(e);return t.shaderSource(i,n),t.compileShader(i),i}const xT=37297;let vT=0;function _T(t,e){const n=t.split(`
`),i=[],r=Math.max(e-6,0),s=Math.min(e+6,n.length);for(let a=r;a<s;a++){const o=a+1;i.push(`${o===e?">":" "} ${o}: ${n[a]}`)}return i.join(`
`)}const km=new Ye;function yT(t){rt._getMatrix(km,rt.workingColorSpace,t);const e=`mat3( ${km.elements.map(n=>n.toFixed(4))} )`;switch(rt.getTransfer(t)){case Xl:return[e,"LinearTransferOETF"];case ut:return[e,"sRGBTransferOETF"];default:return We("WebGLProgram: Unsupported color space: ",t),[e,"LinearTransferOETF"]}}function Om(t,e,n){const i=t.getShaderParameter(e,t.COMPILE_STATUS),s=(t.getShaderInfoLog(e)||"").trim();if(i&&s==="")return"";const a=/ERROR: 0:(\d+)/.exec(s);if(a){const o=parseInt(a[1]);return n.toUpperCase()+`

`+s+`

`+_T(t.getShaderSource(e),o)}else return s}function ST(t,e){const n=yT(e);return[`vec4 ${t}( vec4 value ) {`,`	return ${n[1]}( vec4( value.rgb * ${n[0]}, value.a ) );`,"}"].join(`
`)}const MT={[_x]:"Linear",[yx]:"Reinhard",[Sx]:"Cineon",[Mx]:"ACESFilmic",[Ex]:"AgX",[Tx]:"Neutral",[wx]:"Custom"};function wT(t,e){const n=MT[e];return n===void 0?(We("WebGLProgram: Unsupported toneMapping:",e),"vec3 "+t+"( vec3 color ) { return LinearToneMapping( color ); }"):"vec3 "+t+"( vec3 color ) { return "+n+"ToneMapping( color ); }"}const Qo=new z;function ET(){rt.getLuminanceCoefficients(Qo);const t=Qo.x.toFixed(4),e=Qo.y.toFixed(4),n=Qo.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${t}, ${e}, ${n} );`,"	return dot( weights, rgb );","}"].join(`
`)}function TT(t){return[t.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",t.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(ya).join(`
`)}function bT(t){const e=[];for(const n in t){const i=t[n];i!==!1&&e.push("#define "+n+" "+i)}return e.join(`
`)}function AT(t,e){const n={},i=t.getProgramParameter(e,t.ACTIVE_ATTRIBUTES);for(let r=0;r<i;r++){const s=t.getActiveAttrib(e,r),a=s.name;let o=1;s.type===t.FLOAT_MAT2&&(o=2),s.type===t.FLOAT_MAT3&&(o=3),s.type===t.FLOAT_MAT4&&(o=4),n[a]={type:s.type,location:t.getAttribLocation(e,a),locationSize:o}}return n}function ya(t){return t!==""}function Bm(t,e){const n=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return t.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,n).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function zm(t,e){return t.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}const CT=/^[ \t]*#include +<([\w\d./]+)>/gm;function cf(t){return t.replace(CT,NT)}const RT=new Map;function NT(t,e){let n=Je[e];if(n===void 0){const i=RT.get(e);if(i!==void 0)n=Je[i],We('WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,i);else throw new Error("THREE.WebGLProgram: Can not resolve #include <"+e+">")}return cf(n)}const PT=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function Vm(t){return t.replace(PT,LT)}function LT(t,e,n,i){let r="";for(let s=parseInt(e);s<parseInt(n);s++)r+=i.replace(/\[\s*i\s*\]/g,"[ "+s+" ]").replace(/UNROLLED_LOOP_INDEX/g,s);return r}function Gm(t){let e=`precision ${t.precision} float;
	precision ${t.precision} int;
	precision ${t.precision} sampler2D;
	precision ${t.precision} samplerCube;
	precision ${t.precision} sampler3D;
	precision ${t.precision} sampler2DArray;
	precision ${t.precision} sampler2DShadow;
	precision ${t.precision} samplerCubeShadow;
	precision ${t.precision} sampler2DArrayShadow;
	precision ${t.precision} isampler2D;
	precision ${t.precision} isampler3D;
	precision ${t.precision} isamplerCube;
	precision ${t.precision} isampler2DArray;
	precision ${t.precision} usampler2D;
	precision ${t.precision} usampler3D;
	precision ${t.precision} usamplerCube;
	precision ${t.precision} usampler2DArray;
	`;return t.precision==="highp"?e+=`
#define HIGH_PRECISION`:t.precision==="mediump"?e+=`
#define MEDIUM_PRECISION`:t.precision==="lowp"&&(e+=`
#define LOW_PRECISION`),e}const DT={[fl]:"SHADOWMAP_TYPE_PCF",[_a]:"SHADOWMAP_TYPE_VSM"};function IT(t){return DT[t.shadowMapType]||"SHADOWMAP_TYPE_BASIC"}const UT={[Gr]:"ENVMAP_TYPE_CUBE",[Hs]:"ENVMAP_TYPE_CUBE",[pc]:"ENVMAP_TYPE_CUBE_UV"};function FT(t){return t.envMap===!1?"ENVMAP_TYPE_CUBE":UT[t.envMapMode]||"ENVMAP_TYPE_CUBE"}const kT={[Hs]:"ENVMAP_MODE_REFRACTION"};function OT(t){return t.envMap===!1?"ENVMAP_MODE_REFLECTION":kT[t.envMapMode]||"ENVMAP_MODE_REFLECTION"}const BT={[vx]:"ENVMAP_BLENDING_MULTIPLY",[pS]:"ENVMAP_BLENDING_MIX",[mS]:"ENVMAP_BLENDING_ADD"};function zT(t){return t.envMap===!1?"ENVMAP_BLENDING_NONE":BT[t.combine]||"ENVMAP_BLENDING_NONE"}function VT(t){const e=t.envMapCubeUVHeight;if(e===null)return null;const n=Math.log2(e)-2,i=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,n),7*16)),texelHeight:i,maxMip:n}}function GT(t,e,n,i){const r=t.getContext(),s=n.defines;let a=n.vertexShader,o=n.fragmentShader;const c=IT(n),l=FT(n),h=OT(n),f=zT(n),u=VT(n),p=TT(n),m=bT(s),y=r.createProgram();let x,d,v=n.glslVersion?"#version "+n.glslVersion+`
`:"";n.isRawShaderMaterial?(x=["#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,m].filter(ya).join(`
`),x.length>0&&(x+=`
`),d=["#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,m].filter(ya).join(`
`),d.length>0&&(d+=`
`)):(x=[Gm(n),"#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,m,n.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",n.batching?"#define USE_BATCHING":"",n.batchingColor?"#define USE_BATCHING_COLOR":"",n.instancing?"#define USE_INSTANCING":"",n.instancingColor?"#define USE_INSTANCING_COLOR":"",n.instancingMorph?"#define USE_INSTANCING_MORPH":"",n.useFog&&n.fog?"#define USE_FOG":"",n.useFog&&n.fogExp2?"#define FOG_EXP2":"",n.map?"#define USE_MAP":"",n.envMap?"#define USE_ENVMAP":"",n.envMap?"#define "+h:"",n.lightMap?"#define USE_LIGHTMAP":"",n.aoMap?"#define USE_AOMAP":"",n.bumpMap?"#define USE_BUMPMAP":"",n.normalMap?"#define USE_NORMALMAP":"",n.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",n.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",n.displacementMap?"#define USE_DISPLACEMENTMAP":"",n.emissiveMap?"#define USE_EMISSIVEMAP":"",n.anisotropy?"#define USE_ANISOTROPY":"",n.anisotropyMap?"#define USE_ANISOTROPYMAP":"",n.clearcoatMap?"#define USE_CLEARCOATMAP":"",n.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",n.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",n.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",n.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",n.specularMap?"#define USE_SPECULARMAP":"",n.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",n.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",n.roughnessMap?"#define USE_ROUGHNESSMAP":"",n.metalnessMap?"#define USE_METALNESSMAP":"",n.alphaMap?"#define USE_ALPHAMAP":"",n.alphaHash?"#define USE_ALPHAHASH":"",n.transmission?"#define USE_TRANSMISSION":"",n.transmissionMap?"#define USE_TRANSMISSIONMAP":"",n.thicknessMap?"#define USE_THICKNESSMAP":"",n.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",n.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",n.mapUv?"#define MAP_UV "+n.mapUv:"",n.alphaMapUv?"#define ALPHAMAP_UV "+n.alphaMapUv:"",n.lightMapUv?"#define LIGHTMAP_UV "+n.lightMapUv:"",n.aoMapUv?"#define AOMAP_UV "+n.aoMapUv:"",n.emissiveMapUv?"#define EMISSIVEMAP_UV "+n.emissiveMapUv:"",n.bumpMapUv?"#define BUMPMAP_UV "+n.bumpMapUv:"",n.normalMapUv?"#define NORMALMAP_UV "+n.normalMapUv:"",n.displacementMapUv?"#define DISPLACEMENTMAP_UV "+n.displacementMapUv:"",n.metalnessMapUv?"#define METALNESSMAP_UV "+n.metalnessMapUv:"",n.roughnessMapUv?"#define ROUGHNESSMAP_UV "+n.roughnessMapUv:"",n.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+n.anisotropyMapUv:"",n.clearcoatMapUv?"#define CLEARCOATMAP_UV "+n.clearcoatMapUv:"",n.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+n.clearcoatNormalMapUv:"",n.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+n.clearcoatRoughnessMapUv:"",n.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+n.iridescenceMapUv:"",n.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+n.iridescenceThicknessMapUv:"",n.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+n.sheenColorMapUv:"",n.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+n.sheenRoughnessMapUv:"",n.specularMapUv?"#define SPECULARMAP_UV "+n.specularMapUv:"",n.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+n.specularColorMapUv:"",n.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+n.specularIntensityMapUv:"",n.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+n.transmissionMapUv:"",n.thicknessMapUv?"#define THICKNESSMAP_UV "+n.thicknessMapUv:"",n.vertexTangents&&n.flatShading===!1?"#define USE_TANGENT":"",n.vertexNormals?"#define HAS_NORMAL":"",n.vertexColors?"#define USE_COLOR":"",n.vertexAlphas?"#define USE_COLOR_ALPHA":"",n.vertexUv1s?"#define USE_UV1":"",n.vertexUv2s?"#define USE_UV2":"",n.vertexUv3s?"#define USE_UV3":"",n.pointsUvs?"#define USE_POINTS_UV":"",n.flatShading?"#define FLAT_SHADED":"",n.skinning?"#define USE_SKINNING":"",n.morphTargets?"#define USE_MORPHTARGETS":"",n.morphNormals&&n.flatShading===!1?"#define USE_MORPHNORMALS":"",n.morphColors?"#define USE_MORPHCOLORS":"",n.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+n.morphTextureStride:"",n.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+n.morphTargetsCount:"",n.doubleSided?"#define DOUBLE_SIDED":"",n.flipSided?"#define FLIP_SIDED":"",n.shadowMapEnabled?"#define USE_SHADOWMAP":"",n.shadowMapEnabled?"#define "+c:"",n.sizeAttenuation?"#define USE_SIZEATTENUATION":"",n.numLightProbes>0?"#define USE_LIGHT_PROBES":"",n.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",n.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(ya).join(`
`),d=[Gm(n),"#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,m,n.useFog&&n.fog?"#define USE_FOG":"",n.useFog&&n.fogExp2?"#define FOG_EXP2":"",n.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",n.map?"#define USE_MAP":"",n.matcap?"#define USE_MATCAP":"",n.envMap?"#define USE_ENVMAP":"",n.envMap?"#define "+l:"",n.envMap?"#define "+h:"",n.envMap?"#define "+f:"",u?"#define CUBEUV_TEXEL_WIDTH "+u.texelWidth:"",u?"#define CUBEUV_TEXEL_HEIGHT "+u.texelHeight:"",u?"#define CUBEUV_MAX_MIP "+u.maxMip+".0":"",n.lightMap?"#define USE_LIGHTMAP":"",n.aoMap?"#define USE_AOMAP":"",n.bumpMap?"#define USE_BUMPMAP":"",n.normalMap?"#define USE_NORMALMAP":"",n.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",n.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",n.packedNormalMap?"#define USE_PACKED_NORMALMAP":"",n.emissiveMap?"#define USE_EMISSIVEMAP":"",n.anisotropy?"#define USE_ANISOTROPY":"",n.anisotropyMap?"#define USE_ANISOTROPYMAP":"",n.clearcoat?"#define USE_CLEARCOAT":"",n.clearcoatMap?"#define USE_CLEARCOATMAP":"",n.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",n.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",n.dispersion?"#define USE_DISPERSION":"",n.iridescence?"#define USE_IRIDESCENCE":"",n.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",n.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",n.specularMap?"#define USE_SPECULARMAP":"",n.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",n.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",n.roughnessMap?"#define USE_ROUGHNESSMAP":"",n.metalnessMap?"#define USE_METALNESSMAP":"",n.alphaMap?"#define USE_ALPHAMAP":"",n.alphaTest?"#define USE_ALPHATEST":"",n.alphaHash?"#define USE_ALPHAHASH":"",n.sheen?"#define USE_SHEEN":"",n.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",n.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",n.transmission?"#define USE_TRANSMISSION":"",n.transmissionMap?"#define USE_TRANSMISSIONMAP":"",n.thicknessMap?"#define USE_THICKNESSMAP":"",n.vertexTangents&&n.flatShading===!1?"#define USE_TANGENT":"",n.vertexColors||n.instancingColor?"#define USE_COLOR":"",n.vertexAlphas||n.batchingColor?"#define USE_COLOR_ALPHA":"",n.vertexUv1s?"#define USE_UV1":"",n.vertexUv2s?"#define USE_UV2":"",n.vertexUv3s?"#define USE_UV3":"",n.pointsUvs?"#define USE_POINTS_UV":"",n.gradientMap?"#define USE_GRADIENTMAP":"",n.flatShading?"#define FLAT_SHADED":"",n.doubleSided?"#define DOUBLE_SIDED":"",n.flipSided?"#define FLIP_SIDED":"",n.shadowMapEnabled?"#define USE_SHADOWMAP":"",n.shadowMapEnabled?"#define "+c:"",n.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",n.numLightProbes>0?"#define USE_LIGHT_PROBES":"",n.numLightProbeGrids>0?"#define USE_LIGHT_PROBES_GRID":"",n.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",n.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",n.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",n.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",n.toneMapping!==pi?"#define TONE_MAPPING":"",n.toneMapping!==pi?Je.tonemapping_pars_fragment:"",n.toneMapping!==pi?wT("toneMapping",n.toneMapping):"",n.dithering?"#define DITHERING":"",n.opaque?"#define OPAQUE":"",Je.colorspace_pars_fragment,ST("linearToOutputTexel",n.outputColorSpace),ET(),n.useDepthPacking?"#define DEPTH_PACKING "+n.depthPacking:"",`
`].filter(ya).join(`
`)),a=cf(a),a=Bm(a,n),a=zm(a,n),o=cf(o),o=Bm(o,n),o=zm(o,n),a=Vm(a),o=Vm(o),n.isRawShaderMaterial!==!0&&(v=`#version 300 es
`,x=[p,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+x,d=["#define varying in",n.glslVersion===Qp?"":"layout(location = 0) out highp vec4 pc_fragColor;",n.glslVersion===Qp?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+d);const w=v+x+a,M=v+d+o,E=Fm(r,r.VERTEX_SHADER,w),T=Fm(r,r.FRAGMENT_SHADER,M);r.attachShader(y,E),r.attachShader(y,T),n.index0AttributeName!==void 0?r.bindAttribLocation(y,0,n.index0AttributeName):n.hasPositionAttribute===!0&&r.bindAttribLocation(y,0,"position"),r.linkProgram(y);function C(A){if(t.debug.checkShaderErrors){const L=r.getProgramInfoLog(y)||"",G=r.getShaderInfoLog(E)||"",j=r.getShaderInfoLog(T)||"",k=L.trim(),K=G.trim(),B=j.trim();let U=!0,X=!0;if(r.getProgramParameter(y,r.LINK_STATUS)===!1)if(U=!1,typeof t.debug.onShaderError=="function")t.debug.onShaderError(r,y,E,T);else{const ee=Om(r,E,"vertex"),ie=Om(r,T,"fragment");lt("WebGLProgram: Shader Error "+r.getError()+" - VALIDATE_STATUS "+r.getProgramParameter(y,r.VALIDATE_STATUS)+`

Material Name: `+A.name+`
Material Type: `+A.type+`

Program Info Log: `+k+`
`+ee+`
`+ie)}else k!==""?We("WebGLProgram: Program Info Log:",k):(K===""||B==="")&&(X=!1);X&&(A.diagnostics={runnable:U,programLog:k,vertexShader:{log:K,prefix:x},fragmentShader:{log:B,prefix:d}})}r.deleteShader(E),r.deleteShader(T),_=new xl(r,y),R=AT(r,y)}let _;this.getUniforms=function(){return _===void 0&&C(this),_};let R;this.getAttributes=function(){return R===void 0&&C(this),R};let P=n.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return P===!1&&(P=r.getProgramParameter(y,xT)),P},this.destroy=function(){i.releaseStatesOfProgram(this),r.deleteProgram(y),this.program=void 0},this.type=n.shaderType,this.name=n.shaderName,this.id=vT++,this.cacheKey=e,this.usedTimes=1,this.program=y,this.vertexShader=E,this.fragmentShader=T,this}let HT=0;class WT{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e,n,i){const r=this._getShaderCacheForMaterial(e);return r.has(n)===!1&&(r.add(n),n.usedTimes++),r.has(i)===!1&&(r.add(i),i.usedTimes++),this}remove(e){const n=this.materialCache.get(e);for(const i of n)i.usedTimes--,i.usedTimes===0&&this.shaderCache.delete(i.code);return this.materialCache.delete(e),this}getVertexShaderStage(e){return this._getShaderStage(e.vertexShader)}getFragmentShaderStage(e){return this._getShaderStage(e.fragmentShader)}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){const n=this.materialCache;let i=n.get(e);return i===void 0&&(i=new Set,n.set(e,i)),i}_getShaderStage(e){const n=this.shaderCache;let i=n.get(e);return i===void 0&&(i=new jT(e),n.set(e,i)),i}}class jT{constructor(e){this.id=HT++,this.code=e,this.usedTimes=0}}function XT(t){return t===Hr||t===Hl||t===Wl}function $T(t,e,n,i,r,s){const a=new Fx,o=new WT,c=new Set,l=[],h=new Map,f=i.logarithmicDepthBuffer;let u=i.precision;const p={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distance",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function m(_){return c.add(_),_===0?"uv":`uv${_}`}function y(_,R,P,A,L,G){const j=A.fog,k=L.geometry,K=_.isMeshStandardMaterial||_.isMeshLambertMaterial||_.isMeshPhongMaterial?A.environment:null,B=_.isMeshStandardMaterial||_.isMeshLambertMaterial&&!_.envMap||_.isMeshPhongMaterial&&!_.envMap,U=e.get(_.envMap||K,B),X=U&&U.mapping===pc?U.image.height:null,ee=p[_.type];_.precision!==null&&(u=i.getMaxPrecision(_.precision),u!==_.precision&&We("WebGLProgram.getParameters:",_.precision,"not supported, using",u,"instead."));const ie=k.morphAttributes.position||k.morphAttributes.normal||k.morphAttributes.color,oe=ie!==void 0?ie.length:0;let Ve=0;k.morphAttributes.position!==void 0&&(Ve=1),k.morphAttributes.normal!==void 0&&(Ve=2),k.morphAttributes.color!==void 0&&(Ve=3);let Oe,He,Z,ae;if(ee){const Ne=oi[ee];Oe=Ne.vertexShader,He=Ne.fragmentShader}else{Oe=_.vertexShader,He=_.fragmentShader;const Ne=o.getVertexShaderStage(_),Et=o.getFragmentShaderStage(_);o.update(_,Ne,Et),Z=Ne.id,ae=Et.id}const se=t.getRenderTarget(),he=t.state.buffers.depth.getReversed(),Te=L.isInstancedMesh===!0,_e=L.isBatchedMesh===!0,Qe=!!_.map,Ue=!!_.matcap,qe=!!U,q=!!_.aoMap,pe=!!_.lightMap,ke=!!_.bumpMap&&_.wireframe===!1,je=!!_.normalMap,$e=!!_.displacementMap,be=!!_.emissiveMap,at=!!_.metalnessMap,ze=!!_.roughnessMap,D=_.anisotropy>0,ue=_.clearcoat>0,de=_.dispersion>0,N=_.iridescence>0,S=_.sheen>0,F=_.transmission>0,V=D&&!!_.anisotropyMap,Y=ue&&!!_.clearcoatMap,ce=ue&&!!_.clearcoatNormalMap,fe=ue&&!!_.clearcoatRoughnessMap,J=N&&!!_.iridescenceMap,ne=N&&!!_.iridescenceThicknessMap,ge=S&&!!_.sheenColorMap,De=S&&!!_.sheenRoughnessMap,ye=!!_.specularMap,xe=!!_.specularColorMap,Be=!!_.specularIntensityMap,Ge=F&&!!_.transmissionMap,Ke=F&&!!_.thicknessMap,I=!!_.gradientMap,me=!!_.alphaMap,te=_.alphaTest>0,ve=!!_.alphaHash,Ee=!!_.extensions;let re=pi;_.toneMapped&&(se===null||se.isXRRenderTarget===!0)&&(re=t.toneMapping);const Le={shaderID:ee,shaderType:_.type,shaderName:_.name,vertexShader:Oe,fragmentShader:He,defines:_.defines,customVertexShaderID:Z,customFragmentShaderID:ae,isRawShaderMaterial:_.isRawShaderMaterial===!0,glslVersion:_.glslVersion,precision:u,batching:_e,batchingColor:_e&&L._colorsTexture!==null,instancing:Te,instancingColor:Te&&L.instanceColor!==null,instancingMorph:Te&&L.morphTexture!==null,outputColorSpace:se===null?t.outputColorSpace:se.isXRRenderTarget===!0?se.texture.colorSpace:rt.workingColorSpace,alphaToCoverage:!!_.alphaToCoverage,map:Qe,matcap:Ue,envMap:qe,envMapMode:qe&&U.mapping,envMapCubeUVHeight:X,aoMap:q,lightMap:pe,bumpMap:ke,normalMap:je,displacementMap:$e,emissiveMap:be,normalMapObjectSpace:je&&_.normalMapType===vS,normalMapTangentSpace:je&&_.normalMapType===Yp,packedNormalMap:je&&_.normalMapType===Yp&&XT(_.normalMap.format),metalnessMap:at,roughnessMap:ze,anisotropy:D,anisotropyMap:V,clearcoat:ue,clearcoatMap:Y,clearcoatNormalMap:ce,clearcoatRoughnessMap:fe,dispersion:de,iridescence:N,iridescenceMap:J,iridescenceThicknessMap:ne,sheen:S,sheenColorMap:ge,sheenRoughnessMap:De,specularMap:ye,specularColorMap:xe,specularIntensityMap:Be,transmission:F,transmissionMap:Ge,thicknessMap:Ke,gradientMap:I,opaque:_.transparent===!1&&_.blending===Ls&&_.alphaToCoverage===!1,alphaMap:me,alphaTest:te,alphaHash:ve,combine:_.combine,mapUv:Qe&&m(_.map.channel),aoMapUv:q&&m(_.aoMap.channel),lightMapUv:pe&&m(_.lightMap.channel),bumpMapUv:ke&&m(_.bumpMap.channel),normalMapUv:je&&m(_.normalMap.channel),displacementMapUv:$e&&m(_.displacementMap.channel),emissiveMapUv:be&&m(_.emissiveMap.channel),metalnessMapUv:at&&m(_.metalnessMap.channel),roughnessMapUv:ze&&m(_.roughnessMap.channel),anisotropyMapUv:V&&m(_.anisotropyMap.channel),clearcoatMapUv:Y&&m(_.clearcoatMap.channel),clearcoatNormalMapUv:ce&&m(_.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:fe&&m(_.clearcoatRoughnessMap.channel),iridescenceMapUv:J&&m(_.iridescenceMap.channel),iridescenceThicknessMapUv:ne&&m(_.iridescenceThicknessMap.channel),sheenColorMapUv:ge&&m(_.sheenColorMap.channel),sheenRoughnessMapUv:De&&m(_.sheenRoughnessMap.channel),specularMapUv:ye&&m(_.specularMap.channel),specularColorMapUv:xe&&m(_.specularColorMap.channel),specularIntensityMapUv:Be&&m(_.specularIntensityMap.channel),transmissionMapUv:Ge&&m(_.transmissionMap.channel),thicknessMapUv:Ke&&m(_.thicknessMap.channel),alphaMapUv:me&&m(_.alphaMap.channel),vertexTangents:!!k.attributes.tangent&&(je||D),vertexNormals:!!k.attributes.normal,vertexColors:_.vertexColors,vertexAlphas:_.vertexColors===!0&&!!k.attributes.color&&k.attributes.color.itemSize===4,pointsUvs:L.isPoints===!0&&!!k.attributes.uv&&(Qe||me),fog:!!j,useFog:_.fog===!0,fogExp2:!!j&&j.isFogExp2,flatShading:_.wireframe===!1&&(_.flatShading===!0||k.attributes.normal===void 0&&je===!1&&(_.isMeshLambertMaterial||_.isMeshPhongMaterial||_.isMeshStandardMaterial||_.isMeshPhysicalMaterial)),sizeAttenuation:_.sizeAttenuation===!0,logarithmicDepthBuffer:f,reversedDepthBuffer:he,skinning:L.isSkinnedMesh===!0,hasPositionAttribute:k.attributes.position!==void 0,morphTargets:k.morphAttributes.position!==void 0,morphNormals:k.morphAttributes.normal!==void 0,morphColors:k.morphAttributes.color!==void 0,morphTargetsCount:oe,morphTextureStride:Ve,numDirLights:R.directional.length,numPointLights:R.point.length,numSpotLights:R.spot.length,numSpotLightMaps:R.spotLightMap.length,numRectAreaLights:R.rectArea.length,numHemiLights:R.hemi.length,numDirLightShadows:R.directionalShadowMap.length,numPointLightShadows:R.pointShadowMap.length,numSpotLightShadows:R.spotShadowMap.length,numSpotLightShadowsWithMaps:R.numSpotLightShadowsWithMaps,numLightProbes:R.numLightProbes,numLightProbeGrids:G.length,numClippingPlanes:s.numPlanes,numClipIntersection:s.numIntersection,dithering:_.dithering,shadowMapEnabled:t.shadowMap.enabled&&P.length>0,shadowMapType:t.shadowMap.type,toneMapping:re,decodeVideoTexture:Qe&&_.map.isVideoTexture===!0&&rt.getTransfer(_.map.colorSpace)===ut,decodeVideoTextureEmissive:be&&_.emissiveMap.isVideoTexture===!0&&rt.getTransfer(_.emissiveMap.colorSpace)===ut,premultipliedAlpha:_.premultipliedAlpha,doubleSided:_.side===ci,flipSided:_.side===mn,useDepthPacking:_.depthPacking>=0,depthPacking:_.depthPacking||0,index0AttributeName:_.index0AttributeName,extensionClipCullDistance:Ee&&_.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(Ee&&_.extensions.multiDraw===!0||_e)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:_.customProgramCacheKey()};return Le.vertexUv1s=c.has(1),Le.vertexUv2s=c.has(2),Le.vertexUv3s=c.has(3),c.clear(),Le}function x(_){const R=[];if(_.shaderID?R.push(_.shaderID):(R.push(_.customVertexShaderID),R.push(_.customFragmentShaderID)),_.defines!==void 0)for(const P in _.defines)R.push(P),R.push(_.defines[P]);return _.isRawShaderMaterial===!1&&(d(R,_),v(R,_),R.push(t.outputColorSpace)),R.push(_.customProgramCacheKey),R.join()}function d(_,R){_.push(R.precision),_.push(R.outputColorSpace),_.push(R.envMapMode),_.push(R.envMapCubeUVHeight),_.push(R.mapUv),_.push(R.alphaMapUv),_.push(R.lightMapUv),_.push(R.aoMapUv),_.push(R.bumpMapUv),_.push(R.normalMapUv),_.push(R.displacementMapUv),_.push(R.emissiveMapUv),_.push(R.metalnessMapUv),_.push(R.roughnessMapUv),_.push(R.anisotropyMapUv),_.push(R.clearcoatMapUv),_.push(R.clearcoatNormalMapUv),_.push(R.clearcoatRoughnessMapUv),_.push(R.iridescenceMapUv),_.push(R.iridescenceThicknessMapUv),_.push(R.sheenColorMapUv),_.push(R.sheenRoughnessMapUv),_.push(R.specularMapUv),_.push(R.specularColorMapUv),_.push(R.specularIntensityMapUv),_.push(R.transmissionMapUv),_.push(R.thicknessMapUv),_.push(R.combine),_.push(R.fogExp2),_.push(R.sizeAttenuation),_.push(R.morphTargetsCount),_.push(R.morphAttributeCount),_.push(R.numDirLights),_.push(R.numPointLights),_.push(R.numSpotLights),_.push(R.numSpotLightMaps),_.push(R.numHemiLights),_.push(R.numRectAreaLights),_.push(R.numDirLightShadows),_.push(R.numPointLightShadows),_.push(R.numSpotLightShadows),_.push(R.numSpotLightShadowsWithMaps),_.push(R.numLightProbes),_.push(R.shadowMapType),_.push(R.toneMapping),_.push(R.numClippingPlanes),_.push(R.numClipIntersection),_.push(R.depthPacking)}function v(_,R){a.disableAll(),R.instancing&&a.enable(0),R.instancingColor&&a.enable(1),R.instancingMorph&&a.enable(2),R.matcap&&a.enable(3),R.envMap&&a.enable(4),R.normalMapObjectSpace&&a.enable(5),R.normalMapTangentSpace&&a.enable(6),R.clearcoat&&a.enable(7),R.iridescence&&a.enable(8),R.alphaTest&&a.enable(9),R.vertexColors&&a.enable(10),R.vertexAlphas&&a.enable(11),R.vertexUv1s&&a.enable(12),R.vertexUv2s&&a.enable(13),R.vertexUv3s&&a.enable(14),R.vertexTangents&&a.enable(15),R.anisotropy&&a.enable(16),R.alphaHash&&a.enable(17),R.batching&&a.enable(18),R.dispersion&&a.enable(19),R.batchingColor&&a.enable(20),R.gradientMap&&a.enable(21),R.packedNormalMap&&a.enable(22),R.vertexNormals&&a.enable(23),_.push(a.mask),a.disableAll(),R.fog&&a.enable(0),R.useFog&&a.enable(1),R.flatShading&&a.enable(2),R.logarithmicDepthBuffer&&a.enable(3),R.reversedDepthBuffer&&a.enable(4),R.skinning&&a.enable(5),R.morphTargets&&a.enable(6),R.morphNormals&&a.enable(7),R.morphColors&&a.enable(8),R.premultipliedAlpha&&a.enable(9),R.shadowMapEnabled&&a.enable(10),R.doubleSided&&a.enable(11),R.flipSided&&a.enable(12),R.useDepthPacking&&a.enable(13),R.dithering&&a.enable(14),R.transmission&&a.enable(15),R.sheen&&a.enable(16),R.opaque&&a.enable(17),R.pointsUvs&&a.enable(18),R.decodeVideoTexture&&a.enable(19),R.decodeVideoTextureEmissive&&a.enable(20),R.alphaToCoverage&&a.enable(21),R.numLightProbeGrids>0&&a.enable(22),R.hasPositionAttribute&&a.enable(23),_.push(a.mask)}function w(_){const R=p[_.type];let P;if(R){const A=oi[R];P=g1.clone(A.uniforms)}else P=_.uniforms;return P}function M(_,R){let P=h.get(R);return P!==void 0?++P.usedTimes:(P=new GT(t,R,_,r),l.push(P),h.set(R,P)),P}function E(_){if(--_.usedTimes===0){const R=l.indexOf(_);l[R]=l[l.length-1],l.pop(),h.delete(_.cacheKey),_.destroy()}}function T(_){o.remove(_)}function C(){o.dispose()}return{getParameters:y,getProgramCacheKey:x,getUniforms:w,acquireProgram:M,releaseProgram:E,releaseShaderCache:T,programs:l,dispose:C}}function qT(){let t=new WeakMap;function e(a){return t.has(a)}function n(a){let o=t.get(a);return o===void 0&&(o={},t.set(a,o)),o}function i(a){t.delete(a)}function r(a,o,c){t.get(a)[o]=c}function s(){t=new WeakMap}return{has:e,get:n,remove:i,update:r,dispose:s}}function YT(t,e){return t.groupOrder!==e.groupOrder?t.groupOrder-e.groupOrder:t.renderOrder!==e.renderOrder?t.renderOrder-e.renderOrder:t.material.id!==e.material.id?t.material.id-e.material.id:t.materialVariant!==e.materialVariant?t.materialVariant-e.materialVariant:t.z!==e.z?t.z-e.z:t.id-e.id}function Hm(t,e){return t.groupOrder!==e.groupOrder?t.groupOrder-e.groupOrder:t.renderOrder!==e.renderOrder?t.renderOrder-e.renderOrder:t.z!==e.z?e.z-t.z:t.id-e.id}function Wm(){const t=[];let e=0;const n=[],i=[],r=[];function s(){e=0,n.length=0,i.length=0,r.length=0}function a(u){let p=0;return u.isInstancedMesh&&(p+=2),u.isSkinnedMesh&&(p+=1),p}function o(u,p,m,y,x,d){let v=t[e];return v===void 0?(v={id:u.id,object:u,geometry:p,material:m,materialVariant:a(u),groupOrder:y,renderOrder:u.renderOrder,z:x,group:d},t[e]=v):(v.id=u.id,v.object=u,v.geometry=p,v.material=m,v.materialVariant=a(u),v.groupOrder=y,v.renderOrder=u.renderOrder,v.z=x,v.group=d),e++,v}function c(u,p,m,y,x,d){const v=o(u,p,m,y,x,d);m.transmission>0?i.push(v):m.transparent===!0?r.push(v):n.push(v)}function l(u,p,m,y,x,d){const v=o(u,p,m,y,x,d);m.transmission>0?i.unshift(v):m.transparent===!0?r.unshift(v):n.unshift(v)}function h(u,p,m){n.length>1&&n.sort(u||YT),i.length>1&&i.sort(p||Hm),r.length>1&&r.sort(p||Hm),m&&(n.reverse(),i.reverse(),r.reverse())}function f(){for(let u=e,p=t.length;u<p;u++){const m=t[u];if(m.id===null)break;m.id=null,m.object=null,m.geometry=null,m.material=null,m.group=null}}return{opaque:n,transmissive:i,transparent:r,init:s,push:c,unshift:l,finish:f,sort:h}}function KT(){let t=new WeakMap;function e(i,r){const s=t.get(i);let a;return s===void 0?(a=new Wm,t.set(i,[a])):r>=s.length?(a=new Wm,s.push(a)):a=s[r],a}function n(){t=new WeakMap}return{get:e,dispose:n}}function ZT(){const t={};return{get:function(e){if(t[e.id]!==void 0)return t[e.id];let n;switch(e.type){case"DirectionalLight":n={direction:new z,color:new tt};break;case"SpotLight":n={position:new z,direction:new z,color:new tt,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":n={position:new z,color:new tt,distance:0,decay:0};break;case"HemisphereLight":n={direction:new z,skyColor:new tt,groundColor:new tt};break;case"RectAreaLight":n={color:new tt,position:new z,halfWidth:new z,halfHeight:new z};break}return t[e.id]=n,n}}}function QT(){const t={};return{get:function(e){if(t[e.id]!==void 0)return t[e.id];let n;switch(e.type){case"DirectionalLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new st};break;case"SpotLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new st};break;case"PointLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new st,shadowCameraNear:1,shadowCameraFar:1e3};break}return t[e.id]=n,n}}}let JT=0;function eb(t,e){return(e.castShadow?2:0)-(t.castShadow?2:0)+(e.map?1:0)-(t.map?1:0)}function tb(t){const e=new ZT,n=QT(),i={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let l=0;l<9;l++)i.probe.push(new z);const r=new z,s=new Lt,a=new Lt;function o(l){let h=0,f=0,u=0;for(let R=0;R<9;R++)i.probe[R].set(0,0,0);let p=0,m=0,y=0,x=0,d=0,v=0,w=0,M=0,E=0,T=0,C=0;l.sort(eb);for(let R=0,P=l.length;R<P;R++){const A=l[R],L=A.color,G=A.intensity,j=A.distance;let k=null;if(A.shadow&&A.shadow.map&&(A.shadow.map.texture.format===Hr?k=A.shadow.map.texture:k=A.shadow.map.depthTexture||A.shadow.map.texture),A.isAmbientLight)h+=L.r*G,f+=L.g*G,u+=L.b*G;else if(A.isLightProbe){for(let K=0;K<9;K++)i.probe[K].addScaledVector(A.sh.coefficients[K],G);C++}else if(A.isDirectionalLight){const K=e.get(A);if(K.color.copy(A.color).multiplyScalar(A.intensity),A.castShadow){const B=A.shadow,U=n.get(A);U.shadowIntensity=B.intensity,U.shadowBias=B.bias,U.shadowNormalBias=B.normalBias,U.shadowRadius=B.radius,U.shadowMapSize=B.mapSize,i.directionalShadow[p]=U,i.directionalShadowMap[p]=k,i.directionalShadowMatrix[p]=A.shadow.matrix,v++}i.directional[p]=K,p++}else if(A.isSpotLight){const K=e.get(A);K.position.setFromMatrixPosition(A.matrixWorld),K.color.copy(L).multiplyScalar(G),K.distance=j,K.coneCos=Math.cos(A.angle),K.penumbraCos=Math.cos(A.angle*(1-A.penumbra)),K.decay=A.decay,i.spot[y]=K;const B=A.shadow;if(A.map&&(i.spotLightMap[E]=A.map,E++,B.updateMatrices(A),A.castShadow&&T++),i.spotLightMatrix[y]=B.matrix,A.castShadow){const U=n.get(A);U.shadowIntensity=B.intensity,U.shadowBias=B.bias,U.shadowNormalBias=B.normalBias,U.shadowRadius=B.radius,U.shadowMapSize=B.mapSize,i.spotShadow[y]=U,i.spotShadowMap[y]=k,M++}y++}else if(A.isRectAreaLight){const K=e.get(A);K.color.copy(L).multiplyScalar(G),K.halfWidth.set(A.width*.5,0,0),K.halfHeight.set(0,A.height*.5,0),i.rectArea[x]=K,x++}else if(A.isPointLight){const K=e.get(A);if(K.color.copy(A.color).multiplyScalar(A.intensity),K.distance=A.distance,K.decay=A.decay,A.castShadow){const B=A.shadow,U=n.get(A);U.shadowIntensity=B.intensity,U.shadowBias=B.bias,U.shadowNormalBias=B.normalBias,U.shadowRadius=B.radius,U.shadowMapSize=B.mapSize,U.shadowCameraNear=B.camera.near,U.shadowCameraFar=B.camera.far,i.pointShadow[m]=U,i.pointShadowMap[m]=k,i.pointShadowMatrix[m]=A.shadow.matrix,w++}i.point[m]=K,m++}else if(A.isHemisphereLight){const K=e.get(A);K.skyColor.copy(A.color).multiplyScalar(G),K.groundColor.copy(A.groundColor).multiplyScalar(G),i.hemi[d]=K,d++}}x>0&&(t.has("OES_texture_float_linear")===!0?(i.rectAreaLTC1=Se.LTC_FLOAT_1,i.rectAreaLTC2=Se.LTC_FLOAT_2):(i.rectAreaLTC1=Se.LTC_HALF_1,i.rectAreaLTC2=Se.LTC_HALF_2)),i.ambient[0]=h,i.ambient[1]=f,i.ambient[2]=u;const _=i.hash;(_.directionalLength!==p||_.pointLength!==m||_.spotLength!==y||_.rectAreaLength!==x||_.hemiLength!==d||_.numDirectionalShadows!==v||_.numPointShadows!==w||_.numSpotShadows!==M||_.numSpotMaps!==E||_.numLightProbes!==C)&&(i.directional.length=p,i.spot.length=y,i.rectArea.length=x,i.point.length=m,i.hemi.length=d,i.directionalShadow.length=v,i.directionalShadowMap.length=v,i.pointShadow.length=w,i.pointShadowMap.length=w,i.spotShadow.length=M,i.spotShadowMap.length=M,i.directionalShadowMatrix.length=v,i.pointShadowMatrix.length=w,i.spotLightMatrix.length=M+E-T,i.spotLightMap.length=E,i.numSpotLightShadowsWithMaps=T,i.numLightProbes=C,_.directionalLength=p,_.pointLength=m,_.spotLength=y,_.rectAreaLength=x,_.hemiLength=d,_.numDirectionalShadows=v,_.numPointShadows=w,_.numSpotShadows=M,_.numSpotMaps=E,_.numLightProbes=C,i.version=JT++)}function c(l,h){let f=0,u=0,p=0,m=0,y=0;const x=h.matrixWorldInverse;for(let d=0,v=l.length;d<v;d++){const w=l[d];if(w.isDirectionalLight){const M=i.directional[f];M.direction.setFromMatrixPosition(w.matrixWorld),r.setFromMatrixPosition(w.target.matrixWorld),M.direction.sub(r),M.direction.transformDirection(x),f++}else if(w.isSpotLight){const M=i.spot[p];M.position.setFromMatrixPosition(w.matrixWorld),M.position.applyMatrix4(x),M.direction.setFromMatrixPosition(w.matrixWorld),r.setFromMatrixPosition(w.target.matrixWorld),M.direction.sub(r),M.direction.transformDirection(x),p++}else if(w.isRectAreaLight){const M=i.rectArea[m];M.position.setFromMatrixPosition(w.matrixWorld),M.position.applyMatrix4(x),a.identity(),s.copy(w.matrixWorld),s.premultiply(x),a.extractRotation(s),M.halfWidth.set(w.width*.5,0,0),M.halfHeight.set(0,w.height*.5,0),M.halfWidth.applyMatrix4(a),M.halfHeight.applyMatrix4(a),m++}else if(w.isPointLight){const M=i.point[u];M.position.setFromMatrixPosition(w.matrixWorld),M.position.applyMatrix4(x),u++}else if(w.isHemisphereLight){const M=i.hemi[y];M.direction.setFromMatrixPosition(w.matrixWorld),M.direction.transformDirection(x),y++}}}return{setup:o,setupView:c,state:i}}function jm(t){const e=new tb(t),n=[],i=[],r=[];function s(u){f.camera=u,n.length=0,i.length=0,r.length=0}function a(u){n.push(u)}function o(u){i.push(u)}function c(u){r.push(u)}function l(){e.setup(n)}function h(u){e.setupView(n,u)}const f={lightsArray:n,shadowsArray:i,lightProbeGridArray:r,camera:null,lights:e,transmissionRenderTarget:{},textureUnits:0};return{init:s,state:f,setupLights:l,setupLightsView:h,pushLight:a,pushShadow:o,pushLightProbeGrid:c}}function nb(t){let e=new WeakMap;function n(r,s=0){const a=e.get(r);let o;return a===void 0?(o=new jm(t),e.set(r,[o])):s>=a.length?(o=new jm(t),a.push(o)):o=a[s],o}function i(){e=new WeakMap}return{get:n,dispose:i}}const ib=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,rb=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ).rg;
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ).r;
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( max( 0.0, squared_mean - mean * mean ) );
	gl_FragColor = vec4( mean, std_dev, 0.0, 1.0 );
}`,sb=[new z(1,0,0),new z(-1,0,0),new z(0,1,0),new z(0,-1,0),new z(0,0,1),new z(0,0,-1)],ab=[new z(0,-1,0),new z(0,-1,0),new z(0,0,1),new z(0,0,-1),new z(0,-1,0),new z(0,-1,0)],Xm=new Lt,ha=new z,Eu=new z;function ob(t,e,n){let i=new Vx;const r=new st,s=new st,a=new Ct,o=new y1,c=new S1,l={},h=n.maxTextureSize,f={[pr]:mn,[mn]:pr,[ci]:ci},u=new xi({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new st},radius:{value:4}},vertexShader:ib,fragmentShader:rb}),p=u.clone();p.defines.HORIZONTAL_PASS=1;const m=new on;m.setAttribute("position",new wn(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const y=new kn(m,u),x=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=fl;let d=this.type;this.render=function(T,C,_){if(x.enabled===!1||x.autoUpdate===!1&&x.needsUpdate===!1||T.length===0)return;this.type===Yy&&(We("WebGLShadowMap: PCFSoftShadowMap has been deprecated. Using PCFShadowMap instead."),this.type=fl);const R=t.getRenderTarget(),P=t.getActiveCubeFace(),A=t.getActiveMipmapLevel(),L=t.state;L.setBlending(Ri),L.buffers.depth.getReversed()===!0?L.buffers.color.setClear(0,0,0,0):L.buffers.color.setClear(1,1,1,1),L.buffers.depth.setTest(!0),L.setScissorTest(!1);const G=d!==this.type;G&&C.traverse(function(j){j.material&&(Array.isArray(j.material)?j.material.forEach(k=>k.needsUpdate=!0):j.material.needsUpdate=!0)});for(let j=0,k=T.length;j<k;j++){const K=T[j],B=K.shadow;if(B===void 0){We("WebGLShadowMap:",K,"has no shadow.");continue}if(B.autoUpdate===!1&&B.needsUpdate===!1)continue;r.copy(B.mapSize);const U=B.getFrameExtents();r.multiply(U),s.copy(B.mapSize),(r.x>h||r.y>h)&&(r.x>h&&(s.x=Math.floor(h/U.x),r.x=s.x*U.x,B.mapSize.x=s.x),r.y>h&&(s.y=Math.floor(h/U.y),r.y=s.y*U.y,B.mapSize.y=s.y));const X=t.state.buffers.depth.getReversed();if(B.camera._reversedDepth=X,B.map===null||G===!0){if(B.map!==null&&(B.map.depthTexture!==null&&(B.map.depthTexture.dispose(),B.map.depthTexture=null),B.map.dispose()),this.type===_a){if(K.isPointLight){We("WebGLShadowMap: VSM shadow maps are not supported for PointLights. Use PCF or BasicShadowMap instead.");continue}B.map=new mi(r.x,r.y,{format:Hr,type:Ui,minFilter:Jt,magFilter:Jt,generateMipmaps:!1}),B.map.texture.name=K.name+".shadowMap",B.map.depthTexture=new Ws(r.x,r.y,ui),B.map.depthTexture.name=K.name+".shadowMapDepth",B.map.depthTexture.format=Fi,B.map.depthTexture.compareFunction=null,B.map.depthTexture.minFilter=Wt,B.map.depthTexture.magFilter=Wt}else K.isPointLight?(B.map=new Yx(r.x),B.map.depthTexture=new p1(r.x,gi)):(B.map=new mi(r.x,r.y),B.map.depthTexture=new Ws(r.x,r.y,gi)),B.map.depthTexture.name=K.name+".shadowMap",B.map.depthTexture.format=Fi,this.type===fl?(B.map.depthTexture.compareFunction=X?mh:ph,B.map.depthTexture.minFilter=Jt,B.map.depthTexture.magFilter=Jt):(B.map.depthTexture.compareFunction=null,B.map.depthTexture.minFilter=Wt,B.map.depthTexture.magFilter=Wt);B.camera.updateProjectionMatrix()}const ee=B.map.isWebGLCubeRenderTarget?6:1;for(let ie=0;ie<ee;ie++){if(B.map.isWebGLCubeRenderTarget)t.setRenderTarget(B.map,ie),t.clear();else{ie===0&&(t.setRenderTarget(B.map),t.clear());const oe=B.getViewport(ie);a.set(s.x*oe.x,s.y*oe.y,s.x*oe.z,s.y*oe.w),L.viewport(a)}if(K.isPointLight){const oe=B.camera,Ve=B.matrix,Oe=K.distance||oe.far;Oe!==oe.far&&(oe.far=Oe,oe.updateProjectionMatrix()),ha.setFromMatrixPosition(K.matrixWorld),oe.position.copy(ha),Eu.copy(oe.position),Eu.add(sb[ie]),oe.up.copy(ab[ie]),oe.lookAt(Eu),oe.updateMatrixWorld(),Ve.makeTranslation(-ha.x,-ha.y,-ha.z),Xm.multiplyMatrices(oe.projectionMatrix,oe.matrixWorldInverse),B._frustum.setFromProjectionMatrix(Xm,oe.coordinateSystem,oe.reversedDepth)}else B.updateMatrices(K);i=B.getFrustum(),M(C,_,B.camera,K,this.type)}B.isPointLightShadow!==!0&&this.type===_a&&v(B,_),B.needsUpdate=!1}d=this.type,x.needsUpdate=!1,t.setRenderTarget(R,P,A)};function v(T,C){const _=e.update(y);u.defines.VSM_SAMPLES!==T.blurSamples&&(u.defines.VSM_SAMPLES=T.blurSamples,p.defines.VSM_SAMPLES=T.blurSamples,u.needsUpdate=!0,p.needsUpdate=!0),T.mapPass===null&&(T.mapPass=new mi(r.x,r.y,{format:Hr,type:Ui})),u.uniforms.shadow_pass.value=T.map.depthTexture,u.uniforms.resolution.value=T.mapSize,u.uniforms.radius.value=T.radius,t.setRenderTarget(T.mapPass),t.clear(),t.renderBufferDirect(C,null,_,u,y,null),p.uniforms.shadow_pass.value=T.mapPass.texture,p.uniforms.resolution.value=T.mapSize,p.uniforms.radius.value=T.radius,t.setRenderTarget(T.map),t.clear(),t.renderBufferDirect(C,null,_,p,y,null)}function w(T,C,_,R){let P=null;const A=_.isPointLight===!0?T.customDistanceMaterial:T.customDepthMaterial;if(A!==void 0)P=A;else if(P=_.isPointLight===!0?c:o,t.localClippingEnabled&&C.clipShadows===!0&&Array.isArray(C.clippingPlanes)&&C.clippingPlanes.length!==0||C.displacementMap&&C.displacementScale!==0||C.alphaMap&&C.alphaTest>0||C.map&&C.alphaTest>0||C.alphaToCoverage===!0){const L=P.uuid,G=C.uuid;let j=l[L];j===void 0&&(j={},l[L]=j);let k=j[G];k===void 0&&(k=P.clone(),j[G]=k,C.addEventListener("dispose",E)),P=k}if(P.visible=C.visible,P.wireframe=C.wireframe,R===_a?P.side=C.shadowSide!==null?C.shadowSide:C.side:P.side=C.shadowSide!==null?C.shadowSide:f[C.side],P.alphaMap=C.alphaMap,P.alphaTest=C.alphaToCoverage===!0?.5:C.alphaTest,P.map=C.map,P.clipShadows=C.clipShadows,P.clippingPlanes=C.clippingPlanes,P.clipIntersection=C.clipIntersection,P.displacementMap=C.displacementMap,P.displacementScale=C.displacementScale,P.displacementBias=C.displacementBias,P.wireframeLinewidth=C.wireframeLinewidth,P.linewidth=C.linewidth,_.isPointLight===!0&&P.isMeshDistanceMaterial===!0){const L=t.properties.get(P);L.light=_}return P}function M(T,C,_,R,P){if(T.visible===!1)return;if(T.layers.test(C.layers)&&(T.isMesh||T.isLine||T.isPoints)&&(T.castShadow||T.receiveShadow&&P===_a)&&(!T.frustumCulled||i.intersectsObject(T))){T.modelViewMatrix.multiplyMatrices(_.matrixWorldInverse,T.matrixWorld);const G=e.update(T),j=T.material;if(Array.isArray(j)){const k=G.groups;for(let K=0,B=k.length;K<B;K++){const U=k[K],X=j[U.materialIndex];if(X&&X.visible){const ee=w(T,X,R,P);T.onBeforeShadow(t,T,C,_,G,ee,U),t.renderBufferDirect(_,null,G,ee,T,U),T.onAfterShadow(t,T,C,_,G,ee,U)}}}else if(j.visible){const k=w(T,j,R,P);T.onBeforeShadow(t,T,C,_,G,k,null),t.renderBufferDirect(_,null,G,k,T,null),T.onAfterShadow(t,T,C,_,G,k,null)}}const L=T.children;for(let G=0,j=L.length;G<j;G++)M(L[G],C,_,R,P)}function E(T){T.target.removeEventListener("dispose",E);for(const _ in l){const R=l[_],P=T.target.uuid;P in R&&(R[P].dispose(),delete R[P])}}}function lb(t,e){function n(){let I=!1;const me=new Ct;let te=null;const ve=new Ct(0,0,0,0);return{setMask:function(Ee){te!==Ee&&!I&&(t.colorMask(Ee,Ee,Ee,Ee),te=Ee)},setLocked:function(Ee){I=Ee},setClear:function(Ee,re,Le,Ne,Et){Et===!0&&(Ee*=Ne,re*=Ne,Le*=Ne),me.set(Ee,re,Le,Ne),ve.equals(me)===!1&&(t.clearColor(Ee,re,Le,Ne),ve.copy(me))},reset:function(){I=!1,te=null,ve.set(-1,0,0,0)}}}function i(){let I=!1,me=!1,te=null,ve=null,Ee=null;return{setReversed:function(re){if(me!==re){const Le=e.get("EXT_clip_control");re?Le.clipControlEXT(Le.LOWER_LEFT_EXT,Le.ZERO_TO_ONE_EXT):Le.clipControlEXT(Le.LOWER_LEFT_EXT,Le.NEGATIVE_ONE_TO_ONE_EXT),me=re;const Ne=Ee;Ee=null,this.setClear(Ne)}},getReversed:function(){return me},setTest:function(re){re?se(t.DEPTH_TEST):he(t.DEPTH_TEST)},setMask:function(re){te!==re&&!I&&(t.depthMask(re),te=re)},setFunc:function(re){if(me&&(re=CS[re]),ve!==re){switch(re){case yd:t.depthFunc(t.NEVER);break;case Sd:t.depthFunc(t.ALWAYS);break;case Md:t.depthFunc(t.LESS);break;case Gs:t.depthFunc(t.LEQUAL);break;case wd:t.depthFunc(t.EQUAL);break;case Ed:t.depthFunc(t.GEQUAL);break;case Td:t.depthFunc(t.GREATER);break;case bd:t.depthFunc(t.NOTEQUAL);break;default:t.depthFunc(t.LEQUAL)}ve=re}},setLocked:function(re){I=re},setClear:function(re){Ee!==re&&(Ee=re,me&&(re=1-re),t.clearDepth(re))},reset:function(){I=!1,te=null,ve=null,Ee=null,me=!1}}}function r(){let I=!1,me=null,te=null,ve=null,Ee=null,re=null,Le=null,Ne=null,Et=null;return{setTest:function(mt){I||(mt?se(t.STENCIL_TEST):he(t.STENCIL_TEST))},setMask:function(mt){me!==mt&&!I&&(t.stencilMask(mt),me=mt)},setFunc:function(mt,ei,ti){(te!==mt||ve!==ei||Ee!==ti)&&(t.stencilFunc(mt,ei,ti),te=mt,ve=ei,Ee=ti)},setOp:function(mt,ei,ti){(re!==mt||Le!==ei||Ne!==ti)&&(t.stencilOp(mt,ei,ti),re=mt,Le=ei,Ne=ti)},setLocked:function(mt){I=mt},setClear:function(mt){Et!==mt&&(t.clearStencil(mt),Et=mt)},reset:function(){I=!1,me=null,te=null,ve=null,Ee=null,re=null,Le=null,Ne=null,Et=null}}}const s=new n,a=new i,o=new r,c=new WeakMap,l=new WeakMap;let h={},f={},u={},p=new WeakMap,m=[],y=null,x=!1,d=null,v=null,w=null,M=null,E=null,T=null,C=null,_=new tt(0,0,0),R=0,P=!1,A=null,L=null,G=null,j=null,k=null;const K=t.getParameter(t.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let B=!1,U=0;const X=t.getParameter(t.VERSION);X.indexOf("WebGL")!==-1?(U=parseFloat(/^WebGL (\d)/.exec(X)[1]),B=U>=1):X.indexOf("OpenGL ES")!==-1&&(U=parseFloat(/^OpenGL ES (\d)/.exec(X)[1]),B=U>=2);let ee=null,ie={};const oe=t.getParameter(t.SCISSOR_BOX),Ve=t.getParameter(t.VIEWPORT),Oe=new Ct().fromArray(oe),He=new Ct().fromArray(Ve);function Z(I,me,te,ve){const Ee=new Uint8Array(4),re=t.createTexture();t.bindTexture(I,re),t.texParameteri(I,t.TEXTURE_MIN_FILTER,t.NEAREST),t.texParameteri(I,t.TEXTURE_MAG_FILTER,t.NEAREST);for(let Le=0;Le<te;Le++)I===t.TEXTURE_3D||I===t.TEXTURE_2D_ARRAY?t.texImage3D(me,0,t.RGBA,1,1,ve,0,t.RGBA,t.UNSIGNED_BYTE,Ee):t.texImage2D(me+Le,0,t.RGBA,1,1,0,t.RGBA,t.UNSIGNED_BYTE,Ee);return re}const ae={};ae[t.TEXTURE_2D]=Z(t.TEXTURE_2D,t.TEXTURE_2D,1),ae[t.TEXTURE_CUBE_MAP]=Z(t.TEXTURE_CUBE_MAP,t.TEXTURE_CUBE_MAP_POSITIVE_X,6),ae[t.TEXTURE_2D_ARRAY]=Z(t.TEXTURE_2D_ARRAY,t.TEXTURE_2D_ARRAY,1,1),ae[t.TEXTURE_3D]=Z(t.TEXTURE_3D,t.TEXTURE_3D,1,1),s.setClear(0,0,0,1),a.setClear(1),o.setClear(0),se(t.DEPTH_TEST),a.setFunc(Gs),ke(!1),je(Xp),se(t.CULL_FACE),q(Ri);function se(I){h[I]!==!0&&(t.enable(I),h[I]=!0)}function he(I){h[I]!==!1&&(t.disable(I),h[I]=!1)}function Te(I,me){return u[I]!==me?(t.bindFramebuffer(I,me),u[I]=me,I===t.DRAW_FRAMEBUFFER&&(u[t.FRAMEBUFFER]=me),I===t.FRAMEBUFFER&&(u[t.DRAW_FRAMEBUFFER]=me),!0):!1}function _e(I,me){let te=m,ve=!1;if(I){te=p.get(me),te===void 0&&(te=[],p.set(me,te));const Ee=I.textures;if(te.length!==Ee.length||te[0]!==t.COLOR_ATTACHMENT0){for(let re=0,Le=Ee.length;re<Le;re++)te[re]=t.COLOR_ATTACHMENT0+re;te.length=Ee.length,ve=!0}}else te[0]!==t.BACK&&(te[0]=t.BACK,ve=!0);ve&&t.drawBuffers(te)}function Qe(I){return y!==I?(t.useProgram(I),y=I,!0):!1}const Ue={[Cr]:t.FUNC_ADD,[Zy]:t.FUNC_SUBTRACT,[Qy]:t.FUNC_REVERSE_SUBTRACT};Ue[Jy]=t.MIN,Ue[eS]=t.MAX;const qe={[tS]:t.ZERO,[nS]:t.ONE,[iS]:t.SRC_COLOR,[vd]:t.SRC_ALPHA,[cS]:t.SRC_ALPHA_SATURATE,[oS]:t.DST_COLOR,[sS]:t.DST_ALPHA,[rS]:t.ONE_MINUS_SRC_COLOR,[_d]:t.ONE_MINUS_SRC_ALPHA,[lS]:t.ONE_MINUS_DST_COLOR,[aS]:t.ONE_MINUS_DST_ALPHA,[uS]:t.CONSTANT_COLOR,[dS]:t.ONE_MINUS_CONSTANT_COLOR,[fS]:t.CONSTANT_ALPHA,[hS]:t.ONE_MINUS_CONSTANT_ALPHA};function q(I,me,te,ve,Ee,re,Le,Ne,Et,mt){if(I===Ri){x===!0&&(he(t.BLEND),x=!1);return}if(x===!1&&(se(t.BLEND),x=!0),I!==Ky){if(I!==d||mt!==P){if((v!==Cr||E!==Cr)&&(t.blendEquation(t.FUNC_ADD),v=Cr,E=Cr),mt)switch(I){case Ls:t.blendFuncSeparate(t.ONE,t.ONE_MINUS_SRC_ALPHA,t.ONE,t.ONE_MINUS_SRC_ALPHA);break;case Ar:t.blendFunc(t.ONE,t.ONE);break;case $p:t.blendFuncSeparate(t.ZERO,t.ONE_MINUS_SRC_COLOR,t.ZERO,t.ONE);break;case qp:t.blendFuncSeparate(t.DST_COLOR,t.ONE_MINUS_SRC_ALPHA,t.ZERO,t.ONE);break;default:lt("WebGLState: Invalid blending: ",I);break}else switch(I){case Ls:t.blendFuncSeparate(t.SRC_ALPHA,t.ONE_MINUS_SRC_ALPHA,t.ONE,t.ONE_MINUS_SRC_ALPHA);break;case Ar:t.blendFuncSeparate(t.SRC_ALPHA,t.ONE,t.ONE,t.ONE);break;case $p:lt("WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case qp:lt("WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:lt("WebGLState: Invalid blending: ",I);break}w=null,M=null,T=null,C=null,_.set(0,0,0),R=0,d=I,P=mt}return}Ee=Ee||me,re=re||te,Le=Le||ve,(me!==v||Ee!==E)&&(t.blendEquationSeparate(Ue[me],Ue[Ee]),v=me,E=Ee),(te!==w||ve!==M||re!==T||Le!==C)&&(t.blendFuncSeparate(qe[te],qe[ve],qe[re],qe[Le]),w=te,M=ve,T=re,C=Le),(Ne.equals(_)===!1||Et!==R)&&(t.blendColor(Ne.r,Ne.g,Ne.b,Et),_.copy(Ne),R=Et),d=I,P=!1}function pe(I,me){I.side===ci?he(t.CULL_FACE):se(t.CULL_FACE);let te=I.side===mn;me&&(te=!te),ke(te),I.blending===Ls&&I.transparent===!1?q(Ri):q(I.blending,I.blendEquation,I.blendSrc,I.blendDst,I.blendEquationAlpha,I.blendSrcAlpha,I.blendDstAlpha,I.blendColor,I.blendAlpha,I.premultipliedAlpha),a.setFunc(I.depthFunc),a.setTest(I.depthTest),a.setMask(I.depthWrite),s.setMask(I.colorWrite);const ve=I.stencilWrite;o.setTest(ve),ve&&(o.setMask(I.stencilWriteMask),o.setFunc(I.stencilFunc,I.stencilRef,I.stencilFuncMask),o.setOp(I.stencilFail,I.stencilZFail,I.stencilZPass)),be(I.polygonOffset,I.polygonOffsetFactor,I.polygonOffsetUnits),I.alphaToCoverage===!0?se(t.SAMPLE_ALPHA_TO_COVERAGE):he(t.SAMPLE_ALPHA_TO_COVERAGE)}function ke(I){A!==I&&(I?t.frontFace(t.CW):t.frontFace(t.CCW),A=I)}function je(I){I!==$y?(se(t.CULL_FACE),I!==L&&(I===Xp?t.cullFace(t.BACK):I===qy?t.cullFace(t.FRONT):t.cullFace(t.FRONT_AND_BACK))):he(t.CULL_FACE),L=I}function $e(I){I!==G&&(B&&t.lineWidth(I),G=I)}function be(I,me,te){I?(se(t.POLYGON_OFFSET_FILL),(j!==me||k!==te)&&(j=me,k=te,a.getReversed()&&(me=-me),t.polygonOffset(me,te))):he(t.POLYGON_OFFSET_FILL)}function at(I){I?se(t.SCISSOR_TEST):he(t.SCISSOR_TEST)}function ze(I){I===void 0&&(I=t.TEXTURE0+K-1),ee!==I&&(t.activeTexture(I),ee=I)}function D(I,me,te){te===void 0&&(ee===null?te=t.TEXTURE0+K-1:te=ee);let ve=ie[te];ve===void 0&&(ve={type:void 0,texture:void 0},ie[te]=ve),(ve.type!==I||ve.texture!==me)&&(ee!==te&&(t.activeTexture(te),ee=te),t.bindTexture(I,me||ae[I]),ve.type=I,ve.texture=me)}function ue(){const I=ie[ee];I!==void 0&&I.type!==void 0&&(t.bindTexture(I.type,null),I.type=void 0,I.texture=void 0)}function de(){try{t.compressedTexImage2D(...arguments)}catch(I){lt("WebGLState:",I)}}function N(){try{t.compressedTexImage3D(...arguments)}catch(I){lt("WebGLState:",I)}}function S(){try{t.texSubImage2D(...arguments)}catch(I){lt("WebGLState:",I)}}function F(){try{t.texSubImage3D(...arguments)}catch(I){lt("WebGLState:",I)}}function V(){try{t.compressedTexSubImage2D(...arguments)}catch(I){lt("WebGLState:",I)}}function Y(){try{t.compressedTexSubImage3D(...arguments)}catch(I){lt("WebGLState:",I)}}function ce(){try{t.texStorage2D(...arguments)}catch(I){lt("WebGLState:",I)}}function fe(){try{t.texStorage3D(...arguments)}catch(I){lt("WebGLState:",I)}}function J(){try{t.texImage2D(...arguments)}catch(I){lt("WebGLState:",I)}}function ne(){try{t.texImage3D(...arguments)}catch(I){lt("WebGLState:",I)}}function ge(I){return f[I]!==void 0?f[I]:t.getParameter(I)}function De(I,me){f[I]!==me&&(t.pixelStorei(I,me),f[I]=me)}function ye(I){Oe.equals(I)===!1&&(t.scissor(I.x,I.y,I.z,I.w),Oe.copy(I))}function xe(I){He.equals(I)===!1&&(t.viewport(I.x,I.y,I.z,I.w),He.copy(I))}function Be(I,me){let te=l.get(me);te===void 0&&(te=new WeakMap,l.set(me,te));let ve=te.get(I);ve===void 0&&(ve=t.getUniformBlockIndex(me,I.name),te.set(I,ve))}function Ge(I,me){const ve=l.get(me).get(I);c.get(me)!==ve&&(t.uniformBlockBinding(me,ve,I.__bindingPointIndex),c.set(me,ve))}function Ke(){t.disable(t.BLEND),t.disable(t.CULL_FACE),t.disable(t.DEPTH_TEST),t.disable(t.POLYGON_OFFSET_FILL),t.disable(t.SCISSOR_TEST),t.disable(t.STENCIL_TEST),t.disable(t.SAMPLE_ALPHA_TO_COVERAGE),t.blendEquation(t.FUNC_ADD),t.blendFunc(t.ONE,t.ZERO),t.blendFuncSeparate(t.ONE,t.ZERO,t.ONE,t.ZERO),t.blendColor(0,0,0,0),t.colorMask(!0,!0,!0,!0),t.clearColor(0,0,0,0),t.depthMask(!0),t.depthFunc(t.LESS),a.setReversed(!1),t.clearDepth(1),t.stencilMask(4294967295),t.stencilFunc(t.ALWAYS,0,4294967295),t.stencilOp(t.KEEP,t.KEEP,t.KEEP),t.clearStencil(0),t.cullFace(t.BACK),t.frontFace(t.CCW),t.polygonOffset(0,0),t.activeTexture(t.TEXTURE0),t.bindFramebuffer(t.FRAMEBUFFER,null),t.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),t.bindFramebuffer(t.READ_FRAMEBUFFER,null),t.useProgram(null),t.lineWidth(1),t.scissor(0,0,t.canvas.width,t.canvas.height),t.viewport(0,0,t.canvas.width,t.canvas.height),t.pixelStorei(t.PACK_ALIGNMENT,4),t.pixelStorei(t.UNPACK_ALIGNMENT,4),t.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,!1),t.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),t.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,t.BROWSER_DEFAULT_WEBGL),t.pixelStorei(t.PACK_ROW_LENGTH,0),t.pixelStorei(t.PACK_SKIP_PIXELS,0),t.pixelStorei(t.PACK_SKIP_ROWS,0),t.pixelStorei(t.UNPACK_ROW_LENGTH,0),t.pixelStorei(t.UNPACK_IMAGE_HEIGHT,0),t.pixelStorei(t.UNPACK_SKIP_PIXELS,0),t.pixelStorei(t.UNPACK_SKIP_ROWS,0),t.pixelStorei(t.UNPACK_SKIP_IMAGES,0),h={},f={},ee=null,ie={},u={},p=new WeakMap,m=[],y=null,x=!1,d=null,v=null,w=null,M=null,E=null,T=null,C=null,_=new tt(0,0,0),R=0,P=!1,A=null,L=null,G=null,j=null,k=null,Oe.set(0,0,t.canvas.width,t.canvas.height),He.set(0,0,t.canvas.width,t.canvas.height),s.reset(),a.reset(),o.reset()}return{buffers:{color:s,depth:a,stencil:o},enable:se,disable:he,bindFramebuffer:Te,drawBuffers:_e,useProgram:Qe,setBlending:q,setMaterial:pe,setFlipSided:ke,setCullFace:je,setLineWidth:$e,setPolygonOffset:be,setScissorTest:at,activeTexture:ze,bindTexture:D,unbindTexture:ue,compressedTexImage2D:de,compressedTexImage3D:N,texImage2D:J,texImage3D:ne,pixelStorei:De,getParameter:ge,updateUBOMapping:Be,uniformBlockBinding:Ge,texStorage2D:ce,texStorage3D:fe,texSubImage2D:S,texSubImage3D:F,compressedTexSubImage2D:V,compressedTexSubImage3D:Y,scissor:ye,viewport:xe,reset:Ke}}function cb(t,e,n,i,r,s,a){const o=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,c=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),l=new st,h=new WeakMap,f=new Set;let u;const p=new WeakMap;let m=!1;try{m=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function y(N,S){return m?new OffscreenCanvas(N,S):ql("canvas")}function x(N,S,F){let V=1;const Y=de(N);if((Y.width>F||Y.height>F)&&(V=F/Math.max(Y.width,Y.height)),V<1)if(typeof HTMLImageElement<"u"&&N instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&N instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&N instanceof ImageBitmap||typeof VideoFrame<"u"&&N instanceof VideoFrame){const ce=Math.floor(V*Y.width),fe=Math.floor(V*Y.height);u===void 0&&(u=y(ce,fe));const J=S?y(ce,fe):u;return J.width=ce,J.height=fe,J.getContext("2d").drawImage(N,0,0,ce,fe),We("WebGLRenderer: Texture has been resized from ("+Y.width+"x"+Y.height+") to ("+ce+"x"+fe+")."),J}else return"data"in N&&We("WebGLRenderer: Image in DataTexture is too big ("+Y.width+"x"+Y.height+")."),N;return N}function d(N){return N.generateMipmaps}function v(N){t.generateMipmap(N)}function w(N){return N.isWebGLCubeRenderTarget?t.TEXTURE_CUBE_MAP:N.isWebGL3DRenderTarget?t.TEXTURE_3D:N.isWebGLArrayRenderTarget||N.isCompressedArrayTexture?t.TEXTURE_2D_ARRAY:t.TEXTURE_2D}function M(N,S,F,V,Y,ce=!1){if(N!==null){if(t[N]!==void 0)return t[N];We("WebGLRenderer: Attempt to use non-existing WebGL internal format '"+N+"'")}let fe;V&&(fe=e.get("EXT_texture_norm16"),fe||We("WebGLRenderer: Unable to use normalized textures without EXT_texture_norm16 extension"));let J=S;if(S===t.RED&&(F===t.FLOAT&&(J=t.R32F),F===t.HALF_FLOAT&&(J=t.R16F),F===t.UNSIGNED_BYTE&&(J=t.R8),F===t.UNSIGNED_SHORT&&fe&&(J=fe.R16_EXT),F===t.SHORT&&fe&&(J=fe.R16_SNORM_EXT)),S===t.RED_INTEGER&&(F===t.UNSIGNED_BYTE&&(J=t.R8UI),F===t.UNSIGNED_SHORT&&(J=t.R16UI),F===t.UNSIGNED_INT&&(J=t.R32UI),F===t.BYTE&&(J=t.R8I),F===t.SHORT&&(J=t.R16I),F===t.INT&&(J=t.R32I)),S===t.RG&&(F===t.FLOAT&&(J=t.RG32F),F===t.HALF_FLOAT&&(J=t.RG16F),F===t.UNSIGNED_BYTE&&(J=t.RG8),F===t.UNSIGNED_SHORT&&fe&&(J=fe.RG16_EXT),F===t.SHORT&&fe&&(J=fe.RG16_SNORM_EXT)),S===t.RG_INTEGER&&(F===t.UNSIGNED_BYTE&&(J=t.RG8UI),F===t.UNSIGNED_SHORT&&(J=t.RG16UI),F===t.UNSIGNED_INT&&(J=t.RG32UI),F===t.BYTE&&(J=t.RG8I),F===t.SHORT&&(J=t.RG16I),F===t.INT&&(J=t.RG32I)),S===t.RGB_INTEGER&&(F===t.UNSIGNED_BYTE&&(J=t.RGB8UI),F===t.UNSIGNED_SHORT&&(J=t.RGB16UI),F===t.UNSIGNED_INT&&(J=t.RGB32UI),F===t.BYTE&&(J=t.RGB8I),F===t.SHORT&&(J=t.RGB16I),F===t.INT&&(J=t.RGB32I)),S===t.RGBA_INTEGER&&(F===t.UNSIGNED_BYTE&&(J=t.RGBA8UI),F===t.UNSIGNED_SHORT&&(J=t.RGBA16UI),F===t.UNSIGNED_INT&&(J=t.RGBA32UI),F===t.BYTE&&(J=t.RGBA8I),F===t.SHORT&&(J=t.RGBA16I),F===t.INT&&(J=t.RGBA32I)),S===t.RGB&&(F===t.UNSIGNED_SHORT&&fe&&(J=fe.RGB16_EXT),F===t.SHORT&&fe&&(J=fe.RGB16_SNORM_EXT),F===t.UNSIGNED_INT_5_9_9_9_REV&&(J=t.RGB9_E5),F===t.UNSIGNED_INT_10F_11F_11F_REV&&(J=t.R11F_G11F_B10F)),S===t.RGBA){const ne=ce?Xl:rt.getTransfer(Y);F===t.FLOAT&&(J=t.RGBA32F),F===t.HALF_FLOAT&&(J=t.RGBA16F),F===t.UNSIGNED_BYTE&&(J=ne===ut?t.SRGB8_ALPHA8:t.RGBA8),F===t.UNSIGNED_SHORT&&fe&&(J=fe.RGBA16_EXT),F===t.SHORT&&fe&&(J=fe.RGBA16_SNORM_EXT),F===t.UNSIGNED_SHORT_4_4_4_4&&(J=t.RGBA4),F===t.UNSIGNED_SHORT_5_5_5_1&&(J=t.RGB5_A1)}return(J===t.R16F||J===t.R32F||J===t.RG16F||J===t.RG32F||J===t.RGBA16F||J===t.RGBA32F)&&e.get("EXT_color_buffer_float"),J}function E(N,S){let F;return N?S===null||S===gi||S===Za?F=t.DEPTH24_STENCIL8:S===ui?F=t.DEPTH32F_STENCIL8:S===Ka&&(F=t.DEPTH24_STENCIL8,We("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):S===null||S===gi||S===Za?F=t.DEPTH_COMPONENT24:S===ui?F=t.DEPTH_COMPONENT32F:S===Ka&&(F=t.DEPTH_COMPONENT16),F}function T(N,S){return d(N)===!0||N.isFramebufferTexture&&N.minFilter!==Wt&&N.minFilter!==Jt?Math.log2(Math.max(S.width,S.height))+1:N.mipmaps!==void 0&&N.mipmaps.length>0?N.mipmaps.length:N.isCompressedTexture&&Array.isArray(N.image)?S.mipmaps.length:1}function C(N){const S=N.target;S.removeEventListener("dispose",C),R(S),S.isVideoTexture&&h.delete(S),S.isHTMLTexture&&f.delete(S)}function _(N){const S=N.target;S.removeEventListener("dispose",_),A(S)}function R(N){const S=i.get(N);if(S.__webglInit===void 0)return;const F=N.source,V=p.get(F);if(V){const Y=V[S.__cacheKey];Y.usedTimes--,Y.usedTimes===0&&P(N),Object.keys(V).length===0&&p.delete(F)}i.remove(N)}function P(N){const S=i.get(N);t.deleteTexture(S.__webglTexture);const F=N.source,V=p.get(F);delete V[S.__cacheKey],a.memory.textures--}function A(N){const S=i.get(N);if(N.depthTexture&&(N.depthTexture.dispose(),i.remove(N.depthTexture)),N.isWebGLCubeRenderTarget)for(let V=0;V<6;V++){if(Array.isArray(S.__webglFramebuffer[V]))for(let Y=0;Y<S.__webglFramebuffer[V].length;Y++)t.deleteFramebuffer(S.__webglFramebuffer[V][Y]);else t.deleteFramebuffer(S.__webglFramebuffer[V]);S.__webglDepthbuffer&&t.deleteRenderbuffer(S.__webglDepthbuffer[V])}else{if(Array.isArray(S.__webglFramebuffer))for(let V=0;V<S.__webglFramebuffer.length;V++)t.deleteFramebuffer(S.__webglFramebuffer[V]);else t.deleteFramebuffer(S.__webglFramebuffer);if(S.__webglDepthbuffer&&t.deleteRenderbuffer(S.__webglDepthbuffer),S.__webglMultisampledFramebuffer&&t.deleteFramebuffer(S.__webglMultisampledFramebuffer),S.__webglColorRenderbuffer)for(let V=0;V<S.__webglColorRenderbuffer.length;V++)S.__webglColorRenderbuffer[V]&&t.deleteRenderbuffer(S.__webglColorRenderbuffer[V]);S.__webglDepthRenderbuffer&&t.deleteRenderbuffer(S.__webglDepthRenderbuffer)}const F=N.textures;for(let V=0,Y=F.length;V<Y;V++){const ce=i.get(F[V]);ce.__webglTexture&&(t.deleteTexture(ce.__webglTexture),a.memory.textures--),i.remove(F[V])}i.remove(N)}let L=0;function G(){L=0}function j(){return L}function k(N){L=N}function K(){const N=L;return N>=r.maxTextures&&We("WebGLTextures: Trying to use "+N+" texture units while this GPU supports only "+r.maxTextures),L+=1,N}function B(N){const S=[];return S.push(N.wrapS),S.push(N.wrapT),S.push(N.wrapR||0),S.push(N.magFilter),S.push(N.minFilter),S.push(N.anisotropy),S.push(N.internalFormat),S.push(N.format),S.push(N.type),S.push(N.generateMipmaps),S.push(N.premultiplyAlpha),S.push(N.flipY),S.push(N.unpackAlignment),S.push(N.colorSpace),S.join()}function U(N,S){const F=i.get(N);if(N.isVideoTexture&&D(N),N.isRenderTargetTexture===!1&&N.isExternalTexture!==!0&&N.version>0&&F.__version!==N.version){const V=N.image;if(V===null)We("WebGLRenderer: Texture marked for update but no image data found.");else if(V.complete===!1)We("WebGLRenderer: Texture marked for update but image is incomplete");else{he(F,N,S);return}}else N.isExternalTexture&&(F.__webglTexture=N.sourceTexture?N.sourceTexture:null);n.bindTexture(t.TEXTURE_2D,F.__webglTexture,t.TEXTURE0+S)}function X(N,S){const F=i.get(N);if(N.isRenderTargetTexture===!1&&N.version>0&&F.__version!==N.version){he(F,N,S);return}else N.isExternalTexture&&(F.__webglTexture=N.sourceTexture?N.sourceTexture:null);n.bindTexture(t.TEXTURE_2D_ARRAY,F.__webglTexture,t.TEXTURE0+S)}function ee(N,S){const F=i.get(N);if(N.isRenderTargetTexture===!1&&N.version>0&&F.__version!==N.version){he(F,N,S);return}n.bindTexture(t.TEXTURE_3D,F.__webglTexture,t.TEXTURE0+S)}function ie(N,S){const F=i.get(N);if(N.isCubeDepthTexture!==!0&&N.version>0&&F.__version!==N.version){Te(F,N,S);return}n.bindTexture(t.TEXTURE_CUBE_MAP,F.__webglTexture,t.TEXTURE0+S)}const oe={[Ad]:t.REPEAT,[Ai]:t.CLAMP_TO_EDGE,[Cd]:t.MIRRORED_REPEAT},Ve={[Wt]:t.NEAREST,[gS]:t.NEAREST_MIPMAP_NEAREST,[Co]:t.NEAREST_MIPMAP_LINEAR,[Jt]:t.LINEAR,[Yc]:t.LINEAR_MIPMAP_NEAREST,[Dr]:t.LINEAR_MIPMAP_LINEAR},Oe={[_S]:t.NEVER,[ES]:t.ALWAYS,[yS]:t.LESS,[ph]:t.LEQUAL,[SS]:t.EQUAL,[mh]:t.GEQUAL,[MS]:t.GREATER,[wS]:t.NOTEQUAL};function He(N,S){if(S.type===ui&&e.has("OES_texture_float_linear")===!1&&(S.magFilter===Jt||S.magFilter===Yc||S.magFilter===Co||S.magFilter===Dr||S.minFilter===Jt||S.minFilter===Yc||S.minFilter===Co||S.minFilter===Dr)&&We("WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),t.texParameteri(N,t.TEXTURE_WRAP_S,oe[S.wrapS]),t.texParameteri(N,t.TEXTURE_WRAP_T,oe[S.wrapT]),(N===t.TEXTURE_3D||N===t.TEXTURE_2D_ARRAY)&&t.texParameteri(N,t.TEXTURE_WRAP_R,oe[S.wrapR]),t.texParameteri(N,t.TEXTURE_MAG_FILTER,Ve[S.magFilter]),t.texParameteri(N,t.TEXTURE_MIN_FILTER,Ve[S.minFilter]),S.compareFunction&&(t.texParameteri(N,t.TEXTURE_COMPARE_MODE,t.COMPARE_REF_TO_TEXTURE),t.texParameteri(N,t.TEXTURE_COMPARE_FUNC,Oe[S.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(S.magFilter===Wt||S.minFilter!==Co&&S.minFilter!==Dr||S.type===ui&&e.has("OES_texture_float_linear")===!1)return;if(S.anisotropy>1||i.get(S).__currentAnisotropy){const F=e.get("EXT_texture_filter_anisotropic");t.texParameterf(N,F.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(S.anisotropy,r.getMaxAnisotropy())),i.get(S).__currentAnisotropy=S.anisotropy}}}function Z(N,S){let F=!1;N.__webglInit===void 0&&(N.__webglInit=!0,S.addEventListener("dispose",C));const V=S.source;let Y=p.get(V);Y===void 0&&(Y={},p.set(V,Y));const ce=B(S);if(ce!==N.__cacheKey){Y[ce]===void 0&&(Y[ce]={texture:t.createTexture(),usedTimes:0},a.memory.textures++,F=!0),Y[ce].usedTimes++;const fe=Y[N.__cacheKey];fe!==void 0&&(Y[N.__cacheKey].usedTimes--,fe.usedTimes===0&&P(S)),N.__cacheKey=ce,N.__webglTexture=Y[ce].texture}return F}function ae(N,S,F){return Math.floor(Math.floor(N/F)/S)}function se(N,S,F,V){const ce=N.updateRanges;if(ce.length===0)n.texSubImage2D(t.TEXTURE_2D,0,0,0,S.width,S.height,F,V,S.data);else{ce.sort((De,ye)=>De.start-ye.start);let fe=0;for(let De=1;De<ce.length;De++){const ye=ce[fe],xe=ce[De],Be=ye.start+ye.count,Ge=ae(xe.start,S.width,4),Ke=ae(ye.start,S.width,4);xe.start<=Be+1&&Ge===Ke&&ae(xe.start+xe.count-1,S.width,4)===Ge?ye.count=Math.max(ye.count,xe.start+xe.count-ye.start):(++fe,ce[fe]=xe)}ce.length=fe+1;const J=n.getParameter(t.UNPACK_ROW_LENGTH),ne=n.getParameter(t.UNPACK_SKIP_PIXELS),ge=n.getParameter(t.UNPACK_SKIP_ROWS);n.pixelStorei(t.UNPACK_ROW_LENGTH,S.width);for(let De=0,ye=ce.length;De<ye;De++){const xe=ce[De],Be=Math.floor(xe.start/4),Ge=Math.ceil(xe.count/4),Ke=Be%S.width,I=Math.floor(Be/S.width),me=Ge,te=1;n.pixelStorei(t.UNPACK_SKIP_PIXELS,Ke),n.pixelStorei(t.UNPACK_SKIP_ROWS,I),n.texSubImage2D(t.TEXTURE_2D,0,Ke,I,me,te,F,V,S.data)}N.clearUpdateRanges(),n.pixelStorei(t.UNPACK_ROW_LENGTH,J),n.pixelStorei(t.UNPACK_SKIP_PIXELS,ne),n.pixelStorei(t.UNPACK_SKIP_ROWS,ge)}}function he(N,S,F){let V=t.TEXTURE_2D;(S.isDataArrayTexture||S.isCompressedArrayTexture)&&(V=t.TEXTURE_2D_ARRAY),S.isData3DTexture&&(V=t.TEXTURE_3D);const Y=Z(N,S),ce=S.source;n.bindTexture(V,N.__webglTexture,t.TEXTURE0+F);const fe=i.get(ce);if(ce.version!==fe.__version||Y===!0){if(n.activeTexture(t.TEXTURE0+F),(typeof ImageBitmap<"u"&&S.image instanceof ImageBitmap)===!1){const te=rt.getPrimaries(rt.workingColorSpace),ve=S.colorSpace===er?null:rt.getPrimaries(S.colorSpace),Ee=S.colorSpace===er||te===ve?t.NONE:t.BROWSER_DEFAULT_WEBGL;n.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,S.flipY),n.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),n.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,Ee)}n.pixelStorei(t.UNPACK_ALIGNMENT,S.unpackAlignment);let ne=x(S.image,!1,r.maxTextureSize);ne=ue(S,ne);const ge=s.convert(S.format,S.colorSpace),De=s.convert(S.type);let ye=M(S.internalFormat,ge,De,S.normalized,S.colorSpace,S.isVideoTexture);He(V,S);let xe;const Be=S.mipmaps,Ge=S.isVideoTexture!==!0,Ke=fe.__version===void 0||Y===!0,I=ce.dataReady,me=T(S,ne);if(S.isDepthTexture)ye=E(S.format===Ir,S.type),Ke&&(Ge?n.texStorage2D(t.TEXTURE_2D,1,ye,ne.width,ne.height):n.texImage2D(t.TEXTURE_2D,0,ye,ne.width,ne.height,0,ge,De,null));else if(S.isDataTexture)if(Be.length>0){Ge&&Ke&&n.texStorage2D(t.TEXTURE_2D,me,ye,Be[0].width,Be[0].height);for(let te=0,ve=Be.length;te<ve;te++)xe=Be[te],Ge?I&&n.texSubImage2D(t.TEXTURE_2D,te,0,0,xe.width,xe.height,ge,De,xe.data):n.texImage2D(t.TEXTURE_2D,te,ye,xe.width,xe.height,0,ge,De,xe.data);S.generateMipmaps=!1}else Ge?(Ke&&n.texStorage2D(t.TEXTURE_2D,me,ye,ne.width,ne.height),I&&se(S,ne,ge,De)):n.texImage2D(t.TEXTURE_2D,0,ye,ne.width,ne.height,0,ge,De,ne.data);else if(S.isCompressedTexture)if(S.isCompressedArrayTexture){Ge&&Ke&&n.texStorage3D(t.TEXTURE_2D_ARRAY,me,ye,Be[0].width,Be[0].height,ne.depth);for(let te=0,ve=Be.length;te<ve;te++)if(xe=Be[te],S.format!==qn)if(ge!==null)if(Ge){if(I)if(S.layerUpdates.size>0){const Ee=wm(xe.width,xe.height,S.format,S.type);for(const re of S.layerUpdates){const Le=xe.data.subarray(re*Ee/xe.data.BYTES_PER_ELEMENT,(re+1)*Ee/xe.data.BYTES_PER_ELEMENT);n.compressedTexSubImage3D(t.TEXTURE_2D_ARRAY,te,0,0,re,xe.width,xe.height,1,ge,Le)}S.clearLayerUpdates()}else n.compressedTexSubImage3D(t.TEXTURE_2D_ARRAY,te,0,0,0,xe.width,xe.height,ne.depth,ge,xe.data)}else n.compressedTexImage3D(t.TEXTURE_2D_ARRAY,te,ye,xe.width,xe.height,ne.depth,0,xe.data,0,0);else We("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else Ge?I&&n.texSubImage3D(t.TEXTURE_2D_ARRAY,te,0,0,0,xe.width,xe.height,ne.depth,ge,De,xe.data):n.texImage3D(t.TEXTURE_2D_ARRAY,te,ye,xe.width,xe.height,ne.depth,0,ge,De,xe.data)}else{Ge&&Ke&&n.texStorage2D(t.TEXTURE_2D,me,ye,Be[0].width,Be[0].height);for(let te=0,ve=Be.length;te<ve;te++)xe=Be[te],S.format!==qn?ge!==null?Ge?I&&n.compressedTexSubImage2D(t.TEXTURE_2D,te,0,0,xe.width,xe.height,ge,xe.data):n.compressedTexImage2D(t.TEXTURE_2D,te,ye,xe.width,xe.height,0,xe.data):We("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):Ge?I&&n.texSubImage2D(t.TEXTURE_2D,te,0,0,xe.width,xe.height,ge,De,xe.data):n.texImage2D(t.TEXTURE_2D,te,ye,xe.width,xe.height,0,ge,De,xe.data)}else if(S.isDataArrayTexture)if(Ge){if(Ke&&n.texStorage3D(t.TEXTURE_2D_ARRAY,me,ye,ne.width,ne.height,ne.depth),I)if(S.layerUpdates.size>0){const te=wm(ne.width,ne.height,S.format,S.type);for(const ve of S.layerUpdates){const Ee=ne.data.subarray(ve*te/ne.data.BYTES_PER_ELEMENT,(ve+1)*te/ne.data.BYTES_PER_ELEMENT);n.texSubImage3D(t.TEXTURE_2D_ARRAY,0,0,0,ve,ne.width,ne.height,1,ge,De,Ee)}S.clearLayerUpdates()}else n.texSubImage3D(t.TEXTURE_2D_ARRAY,0,0,0,0,ne.width,ne.height,ne.depth,ge,De,ne.data)}else n.texImage3D(t.TEXTURE_2D_ARRAY,0,ye,ne.width,ne.height,ne.depth,0,ge,De,ne.data);else if(S.isData3DTexture)Ge?(Ke&&n.texStorage3D(t.TEXTURE_3D,me,ye,ne.width,ne.height,ne.depth),I&&n.texSubImage3D(t.TEXTURE_3D,0,0,0,0,ne.width,ne.height,ne.depth,ge,De,ne.data)):n.texImage3D(t.TEXTURE_3D,0,ye,ne.width,ne.height,ne.depth,0,ge,De,ne.data);else if(S.isFramebufferTexture){if(Ke)if(Ge)n.texStorage2D(t.TEXTURE_2D,me,ye,ne.width,ne.height);else{let te=ne.width,ve=ne.height;for(let Ee=0;Ee<me;Ee++)n.texImage2D(t.TEXTURE_2D,Ee,ye,te,ve,0,ge,De,null),te>>=1,ve>>=1}}else if(S.isHTMLTexture){if("texElementImage2D"in t){const te=t.canvas;if(te.hasAttribute("layoutsubtree")||te.setAttribute("layoutsubtree","true"),ne.parentNode!==te){te.appendChild(ne),f.add(S),te.onpaint=ve=>{const Ee=ve.changedElements;for(const re of f)Ee.includes(re.image)&&(re.needsUpdate=!0)},te.requestPaint();return}if(t.texElementImage2D.length===3)t.texElementImage2D(t.TEXTURE_2D,t.RGBA8,ne);else{const Ee=t.RGBA,re=t.RGBA,Le=t.UNSIGNED_BYTE;t.texElementImage2D(t.TEXTURE_2D,0,Ee,re,Le,ne)}t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MIN_FILTER,t.LINEAR),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE)}}else if(Be.length>0){if(Ge&&Ke){const te=de(Be[0]);n.texStorage2D(t.TEXTURE_2D,me,ye,te.width,te.height)}for(let te=0,ve=Be.length;te<ve;te++)xe=Be[te],Ge?I&&n.texSubImage2D(t.TEXTURE_2D,te,0,0,ge,De,xe):n.texImage2D(t.TEXTURE_2D,te,ye,ge,De,xe);S.generateMipmaps=!1}else if(Ge){if(Ke){const te=de(ne);n.texStorage2D(t.TEXTURE_2D,me,ye,te.width,te.height)}I&&n.texSubImage2D(t.TEXTURE_2D,0,0,0,ge,De,ne)}else n.texImage2D(t.TEXTURE_2D,0,ye,ge,De,ne);d(S)&&v(V),fe.__version=ce.version,S.onUpdate&&S.onUpdate(S)}N.__version=S.version}function Te(N,S,F){if(S.image.length!==6)return;const V=Z(N,S),Y=S.source;n.bindTexture(t.TEXTURE_CUBE_MAP,N.__webglTexture,t.TEXTURE0+F);const ce=i.get(Y);if(Y.version!==ce.__version||V===!0){n.activeTexture(t.TEXTURE0+F);const fe=rt.getPrimaries(rt.workingColorSpace),J=S.colorSpace===er?null:rt.getPrimaries(S.colorSpace),ne=S.colorSpace===er||fe===J?t.NONE:t.BROWSER_DEFAULT_WEBGL;n.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,S.flipY),n.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),n.pixelStorei(t.UNPACK_ALIGNMENT,S.unpackAlignment),n.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,ne);const ge=S.isCompressedTexture||S.image[0].isCompressedTexture,De=S.image[0]&&S.image[0].isDataTexture,ye=[];for(let re=0;re<6;re++)!ge&&!De?ye[re]=x(S.image[re],!0,r.maxCubemapSize):ye[re]=De?S.image[re].image:S.image[re],ye[re]=ue(S,ye[re]);const xe=ye[0],Be=s.convert(S.format,S.colorSpace),Ge=s.convert(S.type),Ke=M(S.internalFormat,Be,Ge,S.normalized,S.colorSpace),I=S.isVideoTexture!==!0,me=ce.__version===void 0||V===!0,te=Y.dataReady;let ve=T(S,xe);He(t.TEXTURE_CUBE_MAP,S);let Ee;if(ge){I&&me&&n.texStorage2D(t.TEXTURE_CUBE_MAP,ve,Ke,xe.width,xe.height);for(let re=0;re<6;re++){Ee=ye[re].mipmaps;for(let Le=0;Le<Ee.length;Le++){const Ne=Ee[Le];S.format!==qn?Be!==null?I?te&&n.compressedTexSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le,0,0,Ne.width,Ne.height,Be,Ne.data):n.compressedTexImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le,Ke,Ne.width,Ne.height,0,Ne.data):We("WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):I?te&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le,0,0,Ne.width,Ne.height,Be,Ge,Ne.data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le,Ke,Ne.width,Ne.height,0,Be,Ge,Ne.data)}}}else{if(Ee=S.mipmaps,I&&me){Ee.length>0&&ve++;const re=de(ye[0]);n.texStorage2D(t.TEXTURE_CUBE_MAP,ve,Ke,re.width,re.height)}for(let re=0;re<6;re++)if(De){I?te&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,0,0,0,ye[re].width,ye[re].height,Be,Ge,ye[re].data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,0,Ke,ye[re].width,ye[re].height,0,Be,Ge,ye[re].data);for(let Le=0;Le<Ee.length;Le++){const Et=Ee[Le].image[re].image;I?te&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le+1,0,0,Et.width,Et.height,Be,Ge,Et.data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le+1,Ke,Et.width,Et.height,0,Be,Ge,Et.data)}}else{I?te&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,0,0,0,Be,Ge,ye[re]):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,0,Ke,Be,Ge,ye[re]);for(let Le=0;Le<Ee.length;Le++){const Ne=Ee[Le];I?te&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le+1,0,0,Be,Ge,Ne.image[re]):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+re,Le+1,Ke,Be,Ge,Ne.image[re])}}}d(S)&&v(t.TEXTURE_CUBE_MAP),ce.__version=Y.version,S.onUpdate&&S.onUpdate(S)}N.__version=S.version}function _e(N,S,F,V,Y,ce){const fe=s.convert(F.format,F.colorSpace),J=s.convert(F.type),ne=M(F.internalFormat,fe,J,F.normalized,F.colorSpace),ge=i.get(S),De=i.get(F);if(De.__renderTarget=S,!ge.__hasExternalTextures){const ye=Math.max(1,S.width>>ce),xe=Math.max(1,S.height>>ce);Y===t.TEXTURE_3D||Y===t.TEXTURE_2D_ARRAY?n.texImage3D(Y,ce,ne,ye,xe,S.depth,0,fe,J,null):n.texImage2D(Y,ce,ne,ye,xe,0,fe,J,null)}n.bindFramebuffer(t.FRAMEBUFFER,N),ze(S)?o.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,V,Y,De.__webglTexture,0,at(S)):(Y===t.TEXTURE_2D||Y>=t.TEXTURE_CUBE_MAP_POSITIVE_X&&Y<=t.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&t.framebufferTexture2D(t.FRAMEBUFFER,V,Y,De.__webglTexture,ce),n.bindFramebuffer(t.FRAMEBUFFER,null)}function Qe(N,S,F){if(t.bindRenderbuffer(t.RENDERBUFFER,N),S.depthBuffer){const V=S.depthTexture,Y=V&&V.isDepthTexture?V.type:null,ce=E(S.stencilBuffer,Y),fe=S.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;ze(S)?o.renderbufferStorageMultisampleEXT(t.RENDERBUFFER,at(S),ce,S.width,S.height):F?t.renderbufferStorageMultisample(t.RENDERBUFFER,at(S),ce,S.width,S.height):t.renderbufferStorage(t.RENDERBUFFER,ce,S.width,S.height),t.framebufferRenderbuffer(t.FRAMEBUFFER,fe,t.RENDERBUFFER,N)}else{const V=S.textures;for(let Y=0;Y<V.length;Y++){const ce=V[Y],fe=s.convert(ce.format,ce.colorSpace),J=s.convert(ce.type),ne=M(ce.internalFormat,fe,J,ce.normalized,ce.colorSpace);ze(S)?o.renderbufferStorageMultisampleEXT(t.RENDERBUFFER,at(S),ne,S.width,S.height):F?t.renderbufferStorageMultisample(t.RENDERBUFFER,at(S),ne,S.width,S.height):t.renderbufferStorage(t.RENDERBUFFER,ne,S.width,S.height)}}t.bindRenderbuffer(t.RENDERBUFFER,null)}function Ue(N,S,F){const V=S.isWebGLCubeRenderTarget===!0;if(n.bindFramebuffer(t.FRAMEBUFFER,N),!(S.depthTexture&&S.depthTexture.isDepthTexture))throw new Error("THREE.WebGLTextures: renderTarget.depthTexture must be an instance of THREE.DepthTexture.");const Y=i.get(S.depthTexture);if(Y.__renderTarget=S,(!Y.__webglTexture||S.depthTexture.image.width!==S.width||S.depthTexture.image.height!==S.height)&&(S.depthTexture.image.width=S.width,S.depthTexture.image.height=S.height,S.depthTexture.needsUpdate=!0),V){if(Y.__webglInit===void 0&&(Y.__webglInit=!0,S.depthTexture.addEventListener("dispose",C)),Y.__webglTexture===void 0){Y.__webglTexture=t.createTexture(),n.bindTexture(t.TEXTURE_CUBE_MAP,Y.__webglTexture),He(t.TEXTURE_CUBE_MAP,S.depthTexture);const ge=s.convert(S.depthTexture.format),De=s.convert(S.depthTexture.type);let ye;S.depthTexture.format===Fi?ye=t.DEPTH_COMPONENT24:S.depthTexture.format===Ir&&(ye=t.DEPTH24_STENCIL8);for(let xe=0;xe<6;xe++)t.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+xe,0,ye,S.width,S.height,0,ge,De,null)}}else U(S.depthTexture,0);const ce=Y.__webglTexture,fe=at(S),J=V?t.TEXTURE_CUBE_MAP_POSITIVE_X+F:t.TEXTURE_2D,ne=S.depthTexture.format===Ir?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;if(S.depthTexture.format===Fi)ze(S)?o.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,ne,J,ce,0,fe):t.framebufferTexture2D(t.FRAMEBUFFER,ne,J,ce,0);else if(S.depthTexture.format===Ir)ze(S)?o.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,ne,J,ce,0,fe):t.framebufferTexture2D(t.FRAMEBUFFER,ne,J,ce,0);else throw new Error("THREE.WebGLTextures: Unknown depthTexture format.")}function qe(N){const S=i.get(N),F=N.isWebGLCubeRenderTarget===!0;if(S.__boundDepthTexture!==N.depthTexture){const V=N.depthTexture;if(S.__depthDisposeCallback&&S.__depthDisposeCallback(),V){const Y=()=>{delete S.__boundDepthTexture,delete S.__depthDisposeCallback,V.removeEventListener("dispose",Y)};V.addEventListener("dispose",Y),S.__depthDisposeCallback=Y}S.__boundDepthTexture=V}if(N.depthTexture&&!S.__autoAllocateDepthBuffer)if(F)for(let V=0;V<6;V++)Ue(S.__webglFramebuffer[V],N,V);else{const V=N.texture.mipmaps;V&&V.length>0?Ue(S.__webglFramebuffer[0],N,0):Ue(S.__webglFramebuffer,N,0)}else if(F){S.__webglDepthbuffer=[];for(let V=0;V<6;V++)if(n.bindFramebuffer(t.FRAMEBUFFER,S.__webglFramebuffer[V]),S.__webglDepthbuffer[V]===void 0)S.__webglDepthbuffer[V]=t.createRenderbuffer(),Qe(S.__webglDepthbuffer[V],N,!1);else{const Y=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,ce=S.__webglDepthbuffer[V];t.bindRenderbuffer(t.RENDERBUFFER,ce),t.framebufferRenderbuffer(t.FRAMEBUFFER,Y,t.RENDERBUFFER,ce)}}else{const V=N.texture.mipmaps;if(V&&V.length>0?n.bindFramebuffer(t.FRAMEBUFFER,S.__webglFramebuffer[0]):n.bindFramebuffer(t.FRAMEBUFFER,S.__webglFramebuffer),S.__webglDepthbuffer===void 0)S.__webglDepthbuffer=t.createRenderbuffer(),Qe(S.__webglDepthbuffer,N,!1);else{const Y=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,ce=S.__webglDepthbuffer;t.bindRenderbuffer(t.RENDERBUFFER,ce),t.framebufferRenderbuffer(t.FRAMEBUFFER,Y,t.RENDERBUFFER,ce)}}n.bindFramebuffer(t.FRAMEBUFFER,null)}function q(N,S,F){const V=i.get(N);S!==void 0&&_e(V.__webglFramebuffer,N,N.texture,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,0),F!==void 0&&qe(N)}function pe(N){const S=N.texture,F=i.get(N),V=i.get(S);N.addEventListener("dispose",_);const Y=N.textures,ce=N.isWebGLCubeRenderTarget===!0,fe=Y.length>1;if(fe||(V.__webglTexture===void 0&&(V.__webglTexture=t.createTexture()),V.__version=S.version,a.memory.textures++),ce){F.__webglFramebuffer=[];for(let J=0;J<6;J++)if(S.mipmaps&&S.mipmaps.length>0){F.__webglFramebuffer[J]=[];for(let ne=0;ne<S.mipmaps.length;ne++)F.__webglFramebuffer[J][ne]=t.createFramebuffer()}else F.__webglFramebuffer[J]=t.createFramebuffer()}else{if(S.mipmaps&&S.mipmaps.length>0){F.__webglFramebuffer=[];for(let J=0;J<S.mipmaps.length;J++)F.__webglFramebuffer[J]=t.createFramebuffer()}else F.__webglFramebuffer=t.createFramebuffer();if(fe)for(let J=0,ne=Y.length;J<ne;J++){const ge=i.get(Y[J]);ge.__webglTexture===void 0&&(ge.__webglTexture=t.createTexture(),a.memory.textures++)}if(N.samples>0&&ze(N)===!1){F.__webglMultisampledFramebuffer=t.createFramebuffer(),F.__webglColorRenderbuffer=[],n.bindFramebuffer(t.FRAMEBUFFER,F.__webglMultisampledFramebuffer);for(let J=0;J<Y.length;J++){const ne=Y[J];F.__webglColorRenderbuffer[J]=t.createRenderbuffer(),t.bindRenderbuffer(t.RENDERBUFFER,F.__webglColorRenderbuffer[J]);const ge=s.convert(ne.format,ne.colorSpace),De=s.convert(ne.type),ye=M(ne.internalFormat,ge,De,ne.normalized,ne.colorSpace,N.isXRRenderTarget===!0),xe=at(N);t.renderbufferStorageMultisample(t.RENDERBUFFER,xe,ye,N.width,N.height),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+J,t.RENDERBUFFER,F.__webglColorRenderbuffer[J])}t.bindRenderbuffer(t.RENDERBUFFER,null),N.depthBuffer&&(F.__webglDepthRenderbuffer=t.createRenderbuffer(),Qe(F.__webglDepthRenderbuffer,N,!0)),n.bindFramebuffer(t.FRAMEBUFFER,null)}}if(ce){n.bindTexture(t.TEXTURE_CUBE_MAP,V.__webglTexture),He(t.TEXTURE_CUBE_MAP,S);for(let J=0;J<6;J++)if(S.mipmaps&&S.mipmaps.length>0)for(let ne=0;ne<S.mipmaps.length;ne++)_e(F.__webglFramebuffer[J][ne],N,S,t.COLOR_ATTACHMENT0,t.TEXTURE_CUBE_MAP_POSITIVE_X+J,ne);else _e(F.__webglFramebuffer[J],N,S,t.COLOR_ATTACHMENT0,t.TEXTURE_CUBE_MAP_POSITIVE_X+J,0);d(S)&&v(t.TEXTURE_CUBE_MAP),n.unbindTexture()}else if(fe){for(let J=0,ne=Y.length;J<ne;J++){const ge=Y[J],De=i.get(ge);let ye=t.TEXTURE_2D;(N.isWebGL3DRenderTarget||N.isWebGLArrayRenderTarget)&&(ye=N.isWebGL3DRenderTarget?t.TEXTURE_3D:t.TEXTURE_2D_ARRAY),n.bindTexture(ye,De.__webglTexture),He(ye,ge),_e(F.__webglFramebuffer,N,ge,t.COLOR_ATTACHMENT0+J,ye,0),d(ge)&&v(ye)}n.unbindTexture()}else{let J=t.TEXTURE_2D;if((N.isWebGL3DRenderTarget||N.isWebGLArrayRenderTarget)&&(J=N.isWebGL3DRenderTarget?t.TEXTURE_3D:t.TEXTURE_2D_ARRAY),n.bindTexture(J,V.__webglTexture),He(J,S),S.mipmaps&&S.mipmaps.length>0)for(let ne=0;ne<S.mipmaps.length;ne++)_e(F.__webglFramebuffer[ne],N,S,t.COLOR_ATTACHMENT0,J,ne);else _e(F.__webglFramebuffer,N,S,t.COLOR_ATTACHMENT0,J,0);d(S)&&v(J),n.unbindTexture()}N.depthBuffer&&qe(N)}function ke(N){const S=N.textures;for(let F=0,V=S.length;F<V;F++){const Y=S[F];if(d(Y)){const ce=w(N),fe=i.get(Y).__webglTexture;n.bindTexture(ce,fe),v(ce),n.unbindTexture()}}}const je=[],$e=[];function be(N){if(N.samples>0){if(ze(N)===!1){const S=N.textures,F=N.width,V=N.height;let Y=t.COLOR_BUFFER_BIT;const ce=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,fe=i.get(N),J=S.length>1;if(J)for(let ge=0;ge<S.length;ge++)n.bindFramebuffer(t.FRAMEBUFFER,fe.__webglMultisampledFramebuffer),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+ge,t.RENDERBUFFER,null),n.bindFramebuffer(t.FRAMEBUFFER,fe.__webglFramebuffer),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0+ge,t.TEXTURE_2D,null,0);n.bindFramebuffer(t.READ_FRAMEBUFFER,fe.__webglMultisampledFramebuffer);const ne=N.texture.mipmaps;ne&&ne.length>0?n.bindFramebuffer(t.DRAW_FRAMEBUFFER,fe.__webglFramebuffer[0]):n.bindFramebuffer(t.DRAW_FRAMEBUFFER,fe.__webglFramebuffer);for(let ge=0;ge<S.length;ge++){if(N.resolveDepthBuffer&&(N.depthBuffer&&(Y|=t.DEPTH_BUFFER_BIT),N.stencilBuffer&&N.resolveStencilBuffer&&(Y|=t.STENCIL_BUFFER_BIT)),J){t.framebufferRenderbuffer(t.READ_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.RENDERBUFFER,fe.__webglColorRenderbuffer[ge]);const De=i.get(S[ge]).__webglTexture;t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,De,0)}t.blitFramebuffer(0,0,F,V,0,0,F,V,Y,t.NEAREST),c===!0&&(je.length=0,$e.length=0,je.push(t.COLOR_ATTACHMENT0+ge),N.depthBuffer&&N.resolveDepthBuffer===!1&&(je.push(ce),$e.push(ce),t.invalidateFramebuffer(t.DRAW_FRAMEBUFFER,$e)),t.invalidateFramebuffer(t.READ_FRAMEBUFFER,je))}if(n.bindFramebuffer(t.READ_FRAMEBUFFER,null),n.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),J)for(let ge=0;ge<S.length;ge++){n.bindFramebuffer(t.FRAMEBUFFER,fe.__webglMultisampledFramebuffer),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+ge,t.RENDERBUFFER,fe.__webglColorRenderbuffer[ge]);const De=i.get(S[ge]).__webglTexture;n.bindFramebuffer(t.FRAMEBUFFER,fe.__webglFramebuffer),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0+ge,t.TEXTURE_2D,De,0)}n.bindFramebuffer(t.DRAW_FRAMEBUFFER,fe.__webglMultisampledFramebuffer)}else if(N.depthBuffer&&N.resolveDepthBuffer===!1&&c){const S=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;t.invalidateFramebuffer(t.DRAW_FRAMEBUFFER,[S])}}}function at(N){return Math.min(r.maxSamples,N.samples)}function ze(N){const S=i.get(N);return N.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&S.__useRenderToTexture!==!1}function D(N){const S=a.render.frame;h.get(N)!==S&&(h.set(N,S),N.update())}function ue(N,S){const F=N.colorSpace,V=N.format,Y=N.type;return N.isCompressedTexture===!0||N.isVideoTexture===!0||F!==jl&&F!==er&&(rt.getTransfer(F)===ut?(V!==qn||Y!==In)&&We("WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):lt("WebGLTextures: Unsupported texture color space:",F)),S}function de(N){return typeof HTMLImageElement<"u"&&N instanceof HTMLImageElement?(l.width=N.naturalWidth||N.width,l.height=N.naturalHeight||N.height):typeof VideoFrame<"u"&&N instanceof VideoFrame?(l.width=N.displayWidth,l.height=N.displayHeight):(l.width=N.width,l.height=N.height),l}this.allocateTextureUnit=K,this.resetTextureUnits=G,this.getTextureUnits=j,this.setTextureUnits=k,this.setTexture2D=U,this.setTexture2DArray=X,this.setTexture3D=ee,this.setTextureCube=ie,this.rebindTextures=q,this.setupRenderTarget=pe,this.updateRenderTargetMipmap=ke,this.updateMultisampleRenderTarget=be,this.setupDepthRenderbuffer=qe,this.setupFrameBufferTexture=_e,this.useMultisampledRTT=ze,this.isReversedDepthBuffer=function(){return n.buffers.depth.getReversed()}}function ub(t,e){function n(i,r=er){let s;const a=rt.getTransfer(r);if(i===In)return t.UNSIGNED_BYTE;if(i===ch)return t.UNSIGNED_SHORT_4_4_4_4;if(i===uh)return t.UNSIGNED_SHORT_5_5_5_1;if(i===Rx)return t.UNSIGNED_INT_5_9_9_9_REV;if(i===Nx)return t.UNSIGNED_INT_10F_11F_11F_REV;if(i===Ax)return t.BYTE;if(i===Cx)return t.SHORT;if(i===Ka)return t.UNSIGNED_SHORT;if(i===lh)return t.INT;if(i===gi)return t.UNSIGNED_INT;if(i===ui)return t.FLOAT;if(i===Ui)return t.HALF_FLOAT;if(i===Px)return t.ALPHA;if(i===Lx)return t.RGB;if(i===qn)return t.RGBA;if(i===Fi)return t.DEPTH_COMPONENT;if(i===Ir)return t.DEPTH_STENCIL;if(i===Dx)return t.RED;if(i===dh)return t.RED_INTEGER;if(i===Hr)return t.RG;if(i===fh)return t.RG_INTEGER;if(i===hh)return t.RGBA_INTEGER;if(i===hl||i===pl||i===ml||i===gl)if(a===ut)if(s=e.get("WEBGL_compressed_texture_s3tc_srgb"),s!==null){if(i===hl)return s.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(i===pl)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(i===ml)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(i===gl)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(s=e.get("WEBGL_compressed_texture_s3tc"),s!==null){if(i===hl)return s.COMPRESSED_RGB_S3TC_DXT1_EXT;if(i===pl)return s.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(i===ml)return s.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(i===gl)return s.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(i===Rd||i===Nd||i===Pd||i===Ld)if(s=e.get("WEBGL_compressed_texture_pvrtc"),s!==null){if(i===Rd)return s.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(i===Nd)return s.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(i===Pd)return s.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(i===Ld)return s.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(i===Dd||i===Id||i===Ud||i===Fd||i===kd||i===Hl||i===Od)if(s=e.get("WEBGL_compressed_texture_etc"),s!==null){if(i===Dd||i===Id)return a===ut?s.COMPRESSED_SRGB8_ETC2:s.COMPRESSED_RGB8_ETC2;if(i===Ud)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:s.COMPRESSED_RGBA8_ETC2_EAC;if(i===Fd)return s.COMPRESSED_R11_EAC;if(i===kd)return s.COMPRESSED_SIGNED_R11_EAC;if(i===Hl)return s.COMPRESSED_RG11_EAC;if(i===Od)return s.COMPRESSED_SIGNED_RG11_EAC}else return null;if(i===Bd||i===zd||i===Vd||i===Gd||i===Hd||i===Wd||i===jd||i===Xd||i===$d||i===qd||i===Yd||i===Kd||i===Zd||i===Qd)if(s=e.get("WEBGL_compressed_texture_astc"),s!==null){if(i===Bd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:s.COMPRESSED_RGBA_ASTC_4x4_KHR;if(i===zd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:s.COMPRESSED_RGBA_ASTC_5x4_KHR;if(i===Vd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:s.COMPRESSED_RGBA_ASTC_5x5_KHR;if(i===Gd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:s.COMPRESSED_RGBA_ASTC_6x5_KHR;if(i===Hd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:s.COMPRESSED_RGBA_ASTC_6x6_KHR;if(i===Wd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:s.COMPRESSED_RGBA_ASTC_8x5_KHR;if(i===jd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:s.COMPRESSED_RGBA_ASTC_8x6_KHR;if(i===Xd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:s.COMPRESSED_RGBA_ASTC_8x8_KHR;if(i===$d)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:s.COMPRESSED_RGBA_ASTC_10x5_KHR;if(i===qd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:s.COMPRESSED_RGBA_ASTC_10x6_KHR;if(i===Yd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:s.COMPRESSED_RGBA_ASTC_10x8_KHR;if(i===Kd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:s.COMPRESSED_RGBA_ASTC_10x10_KHR;if(i===Zd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:s.COMPRESSED_RGBA_ASTC_12x10_KHR;if(i===Qd)return a===ut?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:s.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(i===Jd||i===ef||i===tf)if(s=e.get("EXT_texture_compression_bptc"),s!==null){if(i===Jd)return a===ut?s.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:s.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(i===ef)return s.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(i===tf)return s.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(i===nf||i===rf||i===Wl||i===sf)if(s=e.get("EXT_texture_compression_rgtc"),s!==null){if(i===nf)return s.COMPRESSED_RED_RGTC1_EXT;if(i===rf)return s.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(i===Wl)return s.COMPRESSED_RED_GREEN_RGTC2_EXT;if(i===sf)return s.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return i===Za?t.UNSIGNED_INT_24_8:t[i]!==void 0?t[i]:null}return{convert:n}}const db=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,fb=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class hb{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,n){if(this.texture===null){const i=new Hx(e.texture);(e.depthNear!==n.depthNear||e.depthFar!==n.depthFar)&&(this.depthNear=e.depthNear,this.depthFar=e.depthFar),this.texture=i}}getMesh(e){if(this.texture!==null&&this.mesh===null){const n=e.cameras[0].viewport,i=new xi({vertexShader:db,fragmentShader:fb,uniforms:{depthColor:{value:this.texture},depthWidth:{value:n.z},depthHeight:{value:n.w}}});this.mesh=new kn(new gc(20,20),i)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class pb extends qr{constructor(e,n){super();const i=this;let r=null,s=1,a=null,o="local-floor",c=1,l=null,h=null,f=null,u=null,p=null,m=null;const y=typeof XRWebGLBinding<"u",x=new hb,d={},v=n.getContextAttributes();let w=null,M=null;const E=[],T=[],C=new st;let _=null;const R=new Dn;R.viewport=new Ct;const P=new Dn;P.viewport=new Ct;const A=[R,P],L=new w1;let G=null,j=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(Z){let ae=E[Z];return ae===void 0&&(ae=new nu,E[Z]=ae),ae.getTargetRaySpace()},this.getControllerGrip=function(Z){let ae=E[Z];return ae===void 0&&(ae=new nu,E[Z]=ae),ae.getGripSpace()},this.getHand=function(Z){let ae=E[Z];return ae===void 0&&(ae=new nu,E[Z]=ae),ae.getHandSpace()};function k(Z){const ae=T.indexOf(Z.inputSource);if(ae===-1)return;const se=E[ae];se!==void 0&&(se.update(Z.inputSource,Z.frame,l||a),se.dispatchEvent({type:Z.type,data:Z.inputSource}))}function K(){r.removeEventListener("select",k),r.removeEventListener("selectstart",k),r.removeEventListener("selectend",k),r.removeEventListener("squeeze",k),r.removeEventListener("squeezestart",k),r.removeEventListener("squeezeend",k),r.removeEventListener("end",K),r.removeEventListener("inputsourceschange",B);for(let Z=0;Z<E.length;Z++){const ae=T[Z];ae!==null&&(T[Z]=null,E[Z].disconnect(ae))}G=null,j=null,x.reset();for(const Z in d)delete d[Z];e.setRenderTarget(w),p=null,u=null,f=null,r=null,M=null,He.stop(),i.isPresenting=!1,e.setPixelRatio(_),e.setSize(C.width,C.height,!1),i.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(Z){s=Z,i.isPresenting===!0&&We("WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(Z){o=Z,i.isPresenting===!0&&We("WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return l||a},this.setReferenceSpace=function(Z){l=Z},this.getBaseLayer=function(){return u!==null?u:p},this.getBinding=function(){return f===null&&y&&(f=new XRWebGLBinding(r,n)),f},this.getFrame=function(){return m},this.getSession=function(){return r},this.setSession=async function(Z){if(r=Z,r!==null){if(w=e.getRenderTarget(),r.addEventListener("select",k),r.addEventListener("selectstart",k),r.addEventListener("selectend",k),r.addEventListener("squeeze",k),r.addEventListener("squeezestart",k),r.addEventListener("squeezeend",k),r.addEventListener("end",K),r.addEventListener("inputsourceschange",B),v.xrCompatible!==!0&&await n.makeXRCompatible(),_=e.getPixelRatio(),e.getSize(C),y&&"createProjectionLayer"in XRWebGLBinding.prototype){let se=null,he=null,Te=null;v.depth&&(Te=v.stencil?n.DEPTH24_STENCIL8:n.DEPTH_COMPONENT24,se=v.stencil?Ir:Fi,he=v.stencil?Za:gi);const _e={colorFormat:n.RGBA8,depthFormat:Te,scaleFactor:s};f=this.getBinding(),u=f.createProjectionLayer(_e),r.updateRenderState({layers:[u]}),e.setPixelRatio(1),e.setSize(u.textureWidth,u.textureHeight,!1),M=new mi(u.textureWidth,u.textureHeight,{format:qn,type:In,depthTexture:new Ws(u.textureWidth,u.textureHeight,he,void 0,void 0,void 0,void 0,void 0,void 0,se),stencilBuffer:v.stencil,colorSpace:e.outputColorSpace,samples:v.antialias?4:0,resolveDepthBuffer:u.ignoreDepthValues===!1,resolveStencilBuffer:u.ignoreDepthValues===!1})}else{const se={antialias:v.antialias,alpha:!0,depth:v.depth,stencil:v.stencil,framebufferScaleFactor:s};p=new XRWebGLLayer(r,n,se),r.updateRenderState({baseLayer:p}),e.setPixelRatio(1),e.setSize(p.framebufferWidth,p.framebufferHeight,!1),M=new mi(p.framebufferWidth,p.framebufferHeight,{format:qn,type:In,colorSpace:e.outputColorSpace,stencilBuffer:v.stencil,resolveDepthBuffer:p.ignoreDepthValues===!1,resolveStencilBuffer:p.ignoreDepthValues===!1})}M.isXRRenderTarget=!0,this.setFoveation(c),l=null,a=await r.requestReferenceSpace(o),He.setContext(r),He.start(),i.isPresenting=!0,i.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(r!==null)return r.environmentBlendMode},this.getDepthTexture=function(){return x.getDepthTexture()};function B(Z){for(let ae=0;ae<Z.removed.length;ae++){const se=Z.removed[ae],he=T.indexOf(se);he>=0&&(T[he]=null,E[he].disconnect(se))}for(let ae=0;ae<Z.added.length;ae++){const se=Z.added[ae];let he=T.indexOf(se);if(he===-1){for(let _e=0;_e<E.length;_e++)if(_e>=T.length){T.push(se),he=_e;break}else if(T[_e]===null){T[_e]=se,he=_e;break}if(he===-1)break}const Te=E[he];Te&&Te.connect(se)}}const U=new z,X=new z;function ee(Z,ae,se){U.setFromMatrixPosition(ae.matrixWorld),X.setFromMatrixPosition(se.matrixWorld);const he=U.distanceTo(X),Te=ae.projectionMatrix.elements,_e=se.projectionMatrix.elements,Qe=Te[14]/(Te[10]-1),Ue=Te[14]/(Te[10]+1),qe=(Te[9]+1)/Te[5],q=(Te[9]-1)/Te[5],pe=(Te[8]-1)/Te[0],ke=(_e[8]+1)/_e[0],je=Qe*pe,$e=Qe*ke,be=he/(-pe+ke),at=be*-pe;if(ae.matrixWorld.decompose(Z.position,Z.quaternion,Z.scale),Z.translateX(at),Z.translateZ(be),Z.matrixWorld.compose(Z.position,Z.quaternion,Z.scale),Z.matrixWorldInverse.copy(Z.matrixWorld).invert(),Te[10]===-1)Z.projectionMatrix.copy(ae.projectionMatrix),Z.projectionMatrixInverse.copy(ae.projectionMatrixInverse);else{const ze=Qe+be,D=Ue+be,ue=je-at,de=$e+(he-at),N=qe*Ue/D*ze,S=q*Ue/D*ze;Z.projectionMatrix.makePerspective(ue,de,N,S,ze,D),Z.projectionMatrixInverse.copy(Z.projectionMatrix).invert()}}function ie(Z,ae){ae===null?Z.matrixWorld.copy(Z.matrix):Z.matrixWorld.multiplyMatrices(ae.matrixWorld,Z.matrix),Z.matrixWorldInverse.copy(Z.matrixWorld).invert()}this.updateCamera=function(Z){if(r===null)return;let ae=Z.near,se=Z.far;x.texture!==null&&(x.depthNear>0&&(ae=x.depthNear),x.depthFar>0&&(se=x.depthFar)),L.near=P.near=R.near=ae,L.far=P.far=R.far=se,(G!==L.near||j!==L.far)&&(r.updateRenderState({depthNear:L.near,depthFar:L.far}),G=L.near,j=L.far),L.layers.mask=Z.layers.mask|6,R.layers.mask=L.layers.mask&-5,P.layers.mask=L.layers.mask&-3;const he=Z.parent,Te=L.cameras;ie(L,he);for(let _e=0;_e<Te.length;_e++)ie(Te[_e],he);Te.length===2?ee(L,R,P):L.projectionMatrix.copy(R.projectionMatrix),oe(Z,L,he)};function oe(Z,ae,se){se===null?Z.matrix.copy(ae.matrixWorld):(Z.matrix.copy(se.matrixWorld),Z.matrix.invert(),Z.matrix.multiply(ae.matrixWorld)),Z.matrix.decompose(Z.position,Z.quaternion,Z.scale),Z.updateMatrixWorld(!0),Z.projectionMatrix.copy(ae.projectionMatrix),Z.projectionMatrixInverse.copy(ae.projectionMatrixInverse),Z.isPerspectiveCamera&&(Z.fov=Qa*2*Math.atan(1/Z.projectionMatrix.elements[5]),Z.zoom=1)}this.getCamera=function(){return L},this.getFoveation=function(){if(!(u===null&&p===null))return c},this.setFoveation=function(Z){c=Z,u!==null&&(u.fixedFoveation=Z),p!==null&&p.fixedFoveation!==void 0&&(p.fixedFoveation=Z)},this.hasDepthSensing=function(){return x.texture!==null},this.getDepthSensingMesh=function(){return x.getMesh(L)},this.getCameraTexture=function(Z){return d[Z]};let Ve=null;function Oe(Z,ae){if(h=ae.getViewerPose(l||a),m=ae,h!==null){const se=h.views;p!==null&&(e.setRenderTargetFramebuffer(M,p.framebuffer),e.setRenderTarget(M));let he=!1;se.length!==L.cameras.length&&(L.cameras.length=0,he=!0);for(let Ue=0;Ue<se.length;Ue++){const qe=se[Ue];let q=null;if(p!==null)q=p.getViewport(qe);else{const ke=f.getViewSubImage(u,qe);q=ke.viewport,Ue===0&&(e.setRenderTargetTextures(M,ke.colorTexture,ke.depthStencilTexture),e.setRenderTarget(M))}let pe=A[Ue];pe===void 0&&(pe=new Dn,pe.layers.enable(Ue),pe.viewport=new Ct,A[Ue]=pe),pe.matrix.fromArray(qe.transform.matrix),pe.matrix.decompose(pe.position,pe.quaternion,pe.scale),pe.projectionMatrix.fromArray(qe.projectionMatrix),pe.projectionMatrixInverse.copy(pe.projectionMatrix).invert(),pe.viewport.set(q.x,q.y,q.width,q.height),Ue===0&&(L.matrix.copy(pe.matrix),L.matrix.decompose(L.position,L.quaternion,L.scale)),he===!0&&L.cameras.push(pe)}const Te=r.enabledFeatures;if(Te&&Te.includes("depth-sensing")&&r.depthUsage=="gpu-optimized"&&y){f=i.getBinding();const Ue=f.getDepthInformation(se[0]);Ue&&Ue.isValid&&Ue.texture&&x.init(Ue,r.renderState)}if(Te&&Te.includes("camera-access")&&y){e.state.unbindTexture(),f=i.getBinding();for(let Ue=0;Ue<se.length;Ue++){const qe=se[Ue].camera;if(qe){let q=d[qe];q||(q=new Hx,d[qe]=q);const pe=f.getCameraImage(qe);q.sourceTexture=pe}}}}for(let se=0;se<E.length;se++){const he=T[se],Te=E[se];he!==null&&Te!==void 0&&Te.update(he,ae,l||a)}Ve&&Ve(Z,ae),ae.detectedPlanes&&i.dispatchEvent({type:"planesdetected",data:ae}),m=null}const He=new $x;He.setAnimationLoop(Oe),this.setAnimationLoop=function(Z){Ve=Z},this.dispose=function(){}}}const mb=new Lt,ev=new Ye;ev.set(-1,0,0,0,1,0,0,0,1);function gb(t,e){function n(x,d){x.matrixAutoUpdate===!0&&x.updateMatrix(),d.value.copy(x.matrix)}function i(x,d){d.color.getRGB(x.fogColor.value,Wx(t)),d.isFog?(x.fogNear.value=d.near,x.fogFar.value=d.far):d.isFogExp2&&(x.fogDensity.value=d.density)}function r(x,d,v,w,M){d.isNodeMaterial?d.uniformsNeedUpdate=!1:d.isMeshBasicMaterial?s(x,d):d.isMeshLambertMaterial?(s(x,d),d.envMap&&(x.envMapIntensity.value=d.envMapIntensity)):d.isMeshToonMaterial?(s(x,d),f(x,d)):d.isMeshPhongMaterial?(s(x,d),h(x,d),d.envMap&&(x.envMapIntensity.value=d.envMapIntensity)):d.isMeshStandardMaterial?(s(x,d),u(x,d),d.isMeshPhysicalMaterial&&p(x,d,M)):d.isMeshMatcapMaterial?(s(x,d),m(x,d)):d.isMeshDepthMaterial?s(x,d):d.isMeshDistanceMaterial?(s(x,d),y(x,d)):d.isMeshNormalMaterial?s(x,d):d.isLineBasicMaterial?(a(x,d),d.isLineDashedMaterial&&o(x,d)):d.isPointsMaterial?c(x,d,v,w):d.isSpriteMaterial?l(x,d):d.isShadowMaterial?(x.color.value.copy(d.color),x.opacity.value=d.opacity):d.isShaderMaterial&&(d.uniformsNeedUpdate=!1)}function s(x,d){x.opacity.value=d.opacity,d.color&&x.diffuse.value.copy(d.color),d.emissive&&x.emissive.value.copy(d.emissive).multiplyScalar(d.emissiveIntensity),d.map&&(x.map.value=d.map,n(d.map,x.mapTransform)),d.alphaMap&&(x.alphaMap.value=d.alphaMap,n(d.alphaMap,x.alphaMapTransform)),d.bumpMap&&(x.bumpMap.value=d.bumpMap,n(d.bumpMap,x.bumpMapTransform),x.bumpScale.value=d.bumpScale,d.side===mn&&(x.bumpScale.value*=-1)),d.normalMap&&(x.normalMap.value=d.normalMap,n(d.normalMap,x.normalMapTransform),x.normalScale.value.copy(d.normalScale),d.side===mn&&x.normalScale.value.negate()),d.displacementMap&&(x.displacementMap.value=d.displacementMap,n(d.displacementMap,x.displacementMapTransform),x.displacementScale.value=d.displacementScale,x.displacementBias.value=d.displacementBias),d.emissiveMap&&(x.emissiveMap.value=d.emissiveMap,n(d.emissiveMap,x.emissiveMapTransform)),d.specularMap&&(x.specularMap.value=d.specularMap,n(d.specularMap,x.specularMapTransform)),d.alphaTest>0&&(x.alphaTest.value=d.alphaTest);const v=e.get(d),w=v.envMap,M=v.envMapRotation;w&&(x.envMap.value=w,x.envMapRotation.value.setFromMatrix4(mb.makeRotationFromEuler(M)).transpose(),w.isCubeTexture&&w.isRenderTargetTexture===!1&&x.envMapRotation.value.premultiply(ev),x.reflectivity.value=d.reflectivity,x.ior.value=d.ior,x.refractionRatio.value=d.refractionRatio),d.lightMap&&(x.lightMap.value=d.lightMap,x.lightMapIntensity.value=d.lightMapIntensity,n(d.lightMap,x.lightMapTransform)),d.aoMap&&(x.aoMap.value=d.aoMap,x.aoMapIntensity.value=d.aoMapIntensity,n(d.aoMap,x.aoMapTransform))}function a(x,d){x.diffuse.value.copy(d.color),x.opacity.value=d.opacity,d.map&&(x.map.value=d.map,n(d.map,x.mapTransform))}function o(x,d){x.dashSize.value=d.dashSize,x.totalSize.value=d.dashSize+d.gapSize,x.scale.value=d.scale}function c(x,d,v,w){x.diffuse.value.copy(d.color),x.opacity.value=d.opacity,x.size.value=d.size*v,x.scale.value=w*.5,d.map&&(x.map.value=d.map,n(d.map,x.uvTransform)),d.alphaMap&&(x.alphaMap.value=d.alphaMap,n(d.alphaMap,x.alphaMapTransform)),d.alphaTest>0&&(x.alphaTest.value=d.alphaTest)}function l(x,d){x.diffuse.value.copy(d.color),x.opacity.value=d.opacity,x.rotation.value=d.rotation,d.map&&(x.map.value=d.map,n(d.map,x.mapTransform)),d.alphaMap&&(x.alphaMap.value=d.alphaMap,n(d.alphaMap,x.alphaMapTransform)),d.alphaTest>0&&(x.alphaTest.value=d.alphaTest)}function h(x,d){x.specular.value.copy(d.specular),x.shininess.value=Math.max(d.shininess,1e-4)}function f(x,d){d.gradientMap&&(x.gradientMap.value=d.gradientMap)}function u(x,d){x.metalness.value=d.metalness,d.metalnessMap&&(x.metalnessMap.value=d.metalnessMap,n(d.metalnessMap,x.metalnessMapTransform)),x.roughness.value=d.roughness,d.roughnessMap&&(x.roughnessMap.value=d.roughnessMap,n(d.roughnessMap,x.roughnessMapTransform)),d.envMap&&(x.envMapIntensity.value=d.envMapIntensity)}function p(x,d,v){x.ior.value=d.ior,d.sheen>0&&(x.sheenColor.value.copy(d.sheenColor).multiplyScalar(d.sheen),x.sheenRoughness.value=d.sheenRoughness,d.sheenColorMap&&(x.sheenColorMap.value=d.sheenColorMap,n(d.sheenColorMap,x.sheenColorMapTransform)),d.sheenRoughnessMap&&(x.sheenRoughnessMap.value=d.sheenRoughnessMap,n(d.sheenRoughnessMap,x.sheenRoughnessMapTransform))),d.clearcoat>0&&(x.clearcoat.value=d.clearcoat,x.clearcoatRoughness.value=d.clearcoatRoughness,d.clearcoatMap&&(x.clearcoatMap.value=d.clearcoatMap,n(d.clearcoatMap,x.clearcoatMapTransform)),d.clearcoatRoughnessMap&&(x.clearcoatRoughnessMap.value=d.clearcoatRoughnessMap,n(d.clearcoatRoughnessMap,x.clearcoatRoughnessMapTransform)),d.clearcoatNormalMap&&(x.clearcoatNormalMap.value=d.clearcoatNormalMap,n(d.clearcoatNormalMap,x.clearcoatNormalMapTransform),x.clearcoatNormalScale.value.copy(d.clearcoatNormalScale),d.side===mn&&x.clearcoatNormalScale.value.negate())),d.dispersion>0&&(x.dispersion.value=d.dispersion),d.iridescence>0&&(x.iridescence.value=d.iridescence,x.iridescenceIOR.value=d.iridescenceIOR,x.iridescenceThicknessMinimum.value=d.iridescenceThicknessRange[0],x.iridescenceThicknessMaximum.value=d.iridescenceThicknessRange[1],d.iridescenceMap&&(x.iridescenceMap.value=d.iridescenceMap,n(d.iridescenceMap,x.iridescenceMapTransform)),d.iridescenceThicknessMap&&(x.iridescenceThicknessMap.value=d.iridescenceThicknessMap,n(d.iridescenceThicknessMap,x.iridescenceThicknessMapTransform))),d.transmission>0&&(x.transmission.value=d.transmission,x.transmissionSamplerMap.value=v.texture,x.transmissionSamplerSize.value.set(v.width,v.height),d.transmissionMap&&(x.transmissionMap.value=d.transmissionMap,n(d.transmissionMap,x.transmissionMapTransform)),x.thickness.value=d.thickness,d.thicknessMap&&(x.thicknessMap.value=d.thicknessMap,n(d.thicknessMap,x.thicknessMapTransform)),x.attenuationDistance.value=d.attenuationDistance,x.attenuationColor.value.copy(d.attenuationColor)),d.anisotropy>0&&(x.anisotropyVector.value.set(d.anisotropy*Math.cos(d.anisotropyRotation),d.anisotropy*Math.sin(d.anisotropyRotation)),d.anisotropyMap&&(x.anisotropyMap.value=d.anisotropyMap,n(d.anisotropyMap,x.anisotropyMapTransform))),x.specularIntensity.value=d.specularIntensity,x.specularColor.value.copy(d.specularColor),d.specularColorMap&&(x.specularColorMap.value=d.specularColorMap,n(d.specularColorMap,x.specularColorMapTransform)),d.specularIntensityMap&&(x.specularIntensityMap.value=d.specularIntensityMap,n(d.specularIntensityMap,x.specularIntensityMapTransform))}function m(x,d){d.matcap&&(x.matcap.value=d.matcap)}function y(x,d){const v=e.get(d).light;x.referencePosition.value.setFromMatrixPosition(v.matrixWorld),x.nearDistance.value=v.shadow.camera.near,x.farDistance.value=v.shadow.camera.far}return{refreshFogUniforms:i,refreshMaterialUniforms:r}}function xb(t,e,n,i){let r={},s={},a=[];const o=t.getParameter(t.MAX_UNIFORM_BUFFER_BINDINGS);function c(M,E){const T=E.program;i.uniformBlockBinding(M,T)}function l(M,E){let T=r[M.id];T===void 0&&(x(M),T=h(M),r[M.id]=T,M.addEventListener("dispose",v));const C=E.program;i.updateUBOMapping(M,C);const _=e.render.frame;s[M.id]!==_&&(u(M),s[M.id]=_)}function h(M){const E=f();M.__bindingPointIndex=E;const T=t.createBuffer(),C=M.__size,_=M.usage;return t.bindBuffer(t.UNIFORM_BUFFER,T),t.bufferData(t.UNIFORM_BUFFER,C,_),t.bindBuffer(t.UNIFORM_BUFFER,null),t.bindBufferBase(t.UNIFORM_BUFFER,E,T),T}function f(){for(let M=0;M<o;M++)if(a.indexOf(M)===-1)return a.push(M),M;return lt("WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function u(M){const E=r[M.id],T=M.uniforms,C=M.__cache;t.bindBuffer(t.UNIFORM_BUFFER,E);for(let _=0,R=T.length;_<R;_++){const P=T[_];if(Array.isArray(P))for(let A=0,L=P.length;A<L;A++)p(P[A],_,A,C);else p(P,_,0,C)}t.bindBuffer(t.UNIFORM_BUFFER,null)}function p(M,E,T,C){if(y(M,E,T,C)===!0){const _=M.__offset,R=M.value;if(Array.isArray(R)){let P=0;for(let A=0;A<R.length;A++){const L=R[A],G=d(L);m(L,M.__data,P),typeof L!="number"&&typeof L!="boolean"&&!L.isMatrix3&&!ArrayBuffer.isView(L)&&(P+=G.storage/Float32Array.BYTES_PER_ELEMENT)}}else m(R,M.__data,0);t.bufferSubData(t.UNIFORM_BUFFER,_,M.__data)}}function m(M,E,T){typeof M=="number"||typeof M=="boolean"?E[0]=M:M.isMatrix3?(E[0]=M.elements[0],E[1]=M.elements[1],E[2]=M.elements[2],E[3]=0,E[4]=M.elements[3],E[5]=M.elements[4],E[6]=M.elements[5],E[7]=0,E[8]=M.elements[6],E[9]=M.elements[7],E[10]=M.elements[8],E[11]=0):ArrayBuffer.isView(M)?E.set(new M.constructor(M.buffer,M.byteOffset,E.length)):M.toArray(E,T)}function y(M,E,T,C){const _=M.value,R=E+"_"+T;if(C[R]===void 0)return typeof _=="number"||typeof _=="boolean"?C[R]=_:ArrayBuffer.isView(_)?C[R]=_.slice():C[R]=_.clone(),!0;{const P=C[R];if(typeof _=="number"||typeof _=="boolean"){if(P!==_)return C[R]=_,!0}else{if(ArrayBuffer.isView(_))return!0;if(P.equals(_)===!1)return P.copy(_),!0}}return!1}function x(M){const E=M.uniforms;let T=0;const C=16;for(let R=0,P=E.length;R<P;R++){const A=Array.isArray(E[R])?E[R]:[E[R]];for(let L=0,G=A.length;L<G;L++){const j=A[L],k=Array.isArray(j.value)?j.value:[j.value];for(let K=0,B=k.length;K<B;K++){const U=k[K],X=d(U),ee=T%C,ie=ee%X.boundary,oe=ee+ie;T+=ie,oe!==0&&C-oe<X.storage&&(T+=C-oe),j.__data=new Float32Array(X.storage/Float32Array.BYTES_PER_ELEMENT),j.__offset=T,T+=X.storage}}}const _=T%C;return _>0&&(T+=C-_),M.__size=T,M.__cache={},this}function d(M){const E={boundary:0,storage:0};return typeof M=="number"||typeof M=="boolean"?(E.boundary=4,E.storage=4):M.isVector2?(E.boundary=8,E.storage=8):M.isVector3||M.isColor?(E.boundary=16,E.storage=12):M.isVector4?(E.boundary=16,E.storage=16):M.isMatrix3?(E.boundary=48,E.storage=48):M.isMatrix4?(E.boundary=64,E.storage=64):M.isTexture?We("WebGLRenderer: Texture samplers can not be part of an uniforms group."):ArrayBuffer.isView(M)?(E.boundary=16,E.storage=M.byteLength):We("WebGLRenderer: Unsupported uniform value type.",M),E}function v(M){const E=M.target;E.removeEventListener("dispose",v);const T=a.indexOf(E.__bindingPointIndex);a.splice(T,1),t.deleteBuffer(r[E.id]),delete r[E.id],delete s[E.id]}function w(){for(const M in r)t.deleteBuffer(r[M]);a=[],r={},s={}}return{bind:c,update:l,dispose:w}}const vb=new Uint16Array([12469,15057,12620,14925,13266,14620,13807,14376,14323,13990,14545,13625,14713,13328,14840,12882,14931,12528,14996,12233,15039,11829,15066,11525,15080,11295,15085,10976,15082,10705,15073,10495,13880,14564,13898,14542,13977,14430,14158,14124,14393,13732,14556,13410,14702,12996,14814,12596,14891,12291,14937,11834,14957,11489,14958,11194,14943,10803,14921,10506,14893,10278,14858,9960,14484,14039,14487,14025,14499,13941,14524,13740,14574,13468,14654,13106,14743,12678,14818,12344,14867,11893,14889,11509,14893,11180,14881,10751,14852,10428,14812,10128,14765,9754,14712,9466,14764,13480,14764,13475,14766,13440,14766,13347,14769,13070,14786,12713,14816,12387,14844,11957,14860,11549,14868,11215,14855,10751,14825,10403,14782,10044,14729,9651,14666,9352,14599,9029,14967,12835,14966,12831,14963,12804,14954,12723,14936,12564,14917,12347,14900,11958,14886,11569,14878,11247,14859,10765,14828,10401,14784,10011,14727,9600,14660,9289,14586,8893,14508,8533,15111,12234,15110,12234,15104,12216,15092,12156,15067,12010,15028,11776,14981,11500,14942,11205,14902,10752,14861,10393,14812,9991,14752,9570,14682,9252,14603,8808,14519,8445,14431,8145,15209,11449,15208,11451,15202,11451,15190,11438,15163,11384,15117,11274,15055,10979,14994,10648,14932,10343,14871,9936,14803,9532,14729,9218,14645,8742,14556,8381,14461,8020,14365,7603,15273,10603,15272,10607,15267,10619,15256,10631,15231,10614,15182,10535,15118,10389,15042,10167,14963,9787,14883,9447,14800,9115,14710,8665,14615,8318,14514,7911,14411,7507,14279,7198,15314,9675,15313,9683,15309,9712,15298,9759,15277,9797,15229,9773,15166,9668,15084,9487,14995,9274,14898,8910,14800,8539,14697,8234,14590,7790,14479,7409,14367,7067,14178,6621,15337,8619,15337,8631,15333,8677,15325,8769,15305,8871,15264,8940,15202,8909,15119,8775,15022,8565,14916,8328,14804,8009,14688,7614,14569,7287,14448,6888,14321,6483,14088,6171,15350,7402,15350,7419,15347,7480,15340,7613,15322,7804,15287,7973,15229,8057,15148,8012,15046,7846,14933,7611,14810,7357,14682,7069,14552,6656,14421,6316,14251,5948,14007,5528,15356,5942,15356,5977,15353,6119,15348,6294,15332,6551,15302,6824,15249,7044,15171,7122,15070,7050,14949,6861,14818,6611,14679,6349,14538,6067,14398,5651,14189,5311,13935,4958,15359,4123,15359,4153,15356,4296,15353,4646,15338,5160,15311,5508,15263,5829,15188,6042,15088,6094,14966,6001,14826,5796,14678,5543,14527,5287,14377,4985,14133,4586,13869,4257,15360,1563,15360,1642,15358,2076,15354,2636,15341,3350,15317,4019,15273,4429,15203,4732,15105,4911,14981,4932,14836,4818,14679,4621,14517,4386,14359,4156,14083,3795,13808,3437,15360,122,15360,137,15358,285,15355,636,15344,1274,15322,2177,15281,2765,15215,3223,15120,3451,14995,3569,14846,3567,14681,3466,14511,3305,14344,3121,14037,2800,13753,2467,15360,0,15360,1,15359,21,15355,89,15346,253,15325,479,15287,796,15225,1148,15133,1492,15008,1749,14856,1882,14685,1886,14506,1783,14324,1608,13996,1398,13702,1183]);let si=null;function _b(){return si===null&&(si=new u1(vb,16,16,Hr,Ui),si.name="DFG_LUT",si.minFilter=Jt,si.magFilter=Jt,si.wrapS=Ai,si.wrapT=Ai,si.generateMipmaps=!1,si.needsUpdate=!0),si}class yb{constructor(e={}){const{canvas:n=bS(),context:i=null,depth:r=!0,stencil:s=!1,alpha:a=!1,antialias:o=!1,premultipliedAlpha:c=!0,preserveDrawingBuffer:l=!1,powerPreference:h="default",failIfMajorPerformanceCaveat:f=!1,reversedDepthBuffer:u=!1,outputBufferType:p=In}=e;this.isWebGLRenderer=!0;let m;if(i!==null){if(typeof WebGLRenderingContext<"u"&&i instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");m=i.getContextAttributes().alpha}else m=a;const y=p,x=new Set([hh,fh,dh]),d=new Set([In,gi,Ka,Za,ch,uh]),v=new Uint32Array(4),w=new Int32Array(4),M=new z;let E=null,T=null;const C=[],_=[];let R=null;this.domElement=n,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=pi,this.toneMappingExposure=1,this.transmissionResolutionScale=1;const P=this;let A=!1,L=null,G=null,j=null,k=null;this._outputColorSpace=Nn;let K=0,B=0,U=null,X=-1,ee=null;const ie=new Ct,oe=new Ct;let Ve=null;const Oe=new tt(0);let He=0,Z=n.width,ae=n.height,se=1,he=null,Te=null;const _e=new Ct(0,0,Z,ae),Qe=new Ct(0,0,Z,ae);let Ue=!1;const qe=new Vx;let q=!1,pe=!1;const ke=new Lt,je=new z,$e=new Ct,be={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let at=!1;function ze(){return U===null?se:1}let D=i;function ue(b,O){return n.getContext(b,O)}try{const b={alpha:!0,depth:r,stencil:s,antialias:o,premultipliedAlpha:c,preserveDrawingBuffer:l,powerPreference:h,failIfMajorPerformanceCaveat:f};if("setAttribute"in n&&n.setAttribute("data-engine",`three.js r${oh}`),n.addEventListener("webglcontextlost",Et,!1),n.addEventListener("webglcontextrestored",mt,!1),n.addEventListener("webglcontextcreationerror",ei,!1),D===null){const O="webgl2";if(D=ue(O,b),D===null)throw ue(O)?new Error("THREE.WebGLRenderer: Error creating WebGL context with your selected attributes."):new Error("THREE.WebGLRenderer: Error creating WebGL context.")}}catch(b){throw lt("WebGLRenderer: "+b.message),b}let de,N,S,F,V,Y,ce,fe,J,ne,ge,De,ye,xe,Be,Ge,Ke,I,me,te,ve,Ee,re;function Le(){de=new _E(D),de.init(),ve=new ub(D,de),N=new dE(D,de,e,ve),S=new lb(D,de),N.reversedDepthBuffer&&u&&S.buffers.depth.setReversed(!0),G=D.createFramebuffer(),j=D.createFramebuffer(),k=D.createFramebuffer(),F=new ME(D),V=new qT,Y=new cb(D,de,S,V,N,ve,F),ce=new vE(P),fe=new b1(D),Ee=new cE(D,fe),J=new yE(D,fe,F,Ee),ne=new EE(D,J,fe,Ee,F),I=new wE(D,N,Y),Be=new fE(V),ge=new $T(P,ce,de,N,Ee,Be),De=new gb(P,V),ye=new KT,xe=new nb(de),Ke=new lE(P,ce,S,ne,m,c),Ge=new ob(P,ne,N),re=new xb(D,F,N,S),me=new uE(D,de,F),te=new SE(D,de,F),F.programs=ge.programs,P.capabilities=N,P.extensions=de,P.properties=V,P.renderLists=ye,P.shadowMap=Ge,P.state=S,P.info=F}Le(),y!==In&&(R=new bE(y,n.width,n.height,o,r,s));const Ne=new pb(P,D);this.xr=Ne,this.getContext=function(){return D},this.getContextAttributes=function(){return D.getContextAttributes()},this.forceContextLoss=function(){const b=de.get("WEBGL_lose_context");b&&b.loseContext()},this.forceContextRestore=function(){const b=de.get("WEBGL_lose_context");b&&b.restoreContext()},this.getPixelRatio=function(){return se},this.setPixelRatio=function(b){b!==void 0&&(se=b,this.setSize(Z,ae,!1))},this.getSize=function(b){return b.set(Z,ae)},this.setSize=function(b,O,$=!0){if(Ne.isPresenting){We("WebGLRenderer: Can't change size while VR device is presenting.");return}Z=b,ae=O,n.width=Math.floor(b*se),n.height=Math.floor(O*se),$===!0&&(n.style.width=b+"px",n.style.height=O+"px"),R!==null&&R.setSize(n.width,n.height),this.setViewport(0,0,b,O)},this.getDrawingBufferSize=function(b){return b.set(Z*se,ae*se).floor()},this.setDrawingBufferSize=function(b,O,$){Z=b,ae=O,se=$,n.width=Math.floor(b*$),n.height=Math.floor(O*$),this.setViewport(0,0,b,O)},this.setEffects=function(b){if(y===In){lt("WebGLRenderer: setEffects() requires outputBufferType set to HalfFloatType or FloatType.");return}if(b){for(let O=0;O<b.length;O++)if(b[O].isOutputPass===!0){We("WebGLRenderer: OutputPass is not needed in setEffects(). Tone mapping and color space conversion are applied automatically.");break}}R.setEffects(b||[])},this.getCurrentViewport=function(b){return b.copy(ie)},this.getViewport=function(b){return b.copy(_e)},this.setViewport=function(b,O,$,H){b.isVector4?_e.set(b.x,b.y,b.z,b.w):_e.set(b,O,$,H),S.viewport(ie.copy(_e).multiplyScalar(se).round())},this.getScissor=function(b){return b.copy(Qe)},this.setScissor=function(b,O,$,H){b.isVector4?Qe.set(b.x,b.y,b.z,b.w):Qe.set(b,O,$,H),S.scissor(oe.copy(Qe).multiplyScalar(se).round())},this.getScissorTest=function(){return Ue},this.setScissorTest=function(b){S.setScissorTest(Ue=b)},this.setOpaqueSort=function(b){he=b},this.setTransparentSort=function(b){Te=b},this.getClearColor=function(b){return b.copy(Ke.getClearColor())},this.setClearColor=function(){Ke.setClearColor(...arguments)},this.getClearAlpha=function(){return Ke.getClearAlpha()},this.setClearAlpha=function(){Ke.setClearAlpha(...arguments)},this.clear=function(b=!0,O=!0,$=!0){let H=0;if(b){let W=!1;if(U!==null){const we=U.texture.format;W=x.has(we)}if(W){const we=U.texture.type,Ce=d.has(we),Me=Ke.getClearColor(),Pe=Ke.getClearAlpha(),Ie=Me.r,Ze=Me.g,et=Me.b;Ce?(v[0]=Ie,v[1]=Ze,v[2]=et,v[3]=Pe,D.clearBufferuiv(D.COLOR,0,v)):(w[0]=Ie,w[1]=Ze,w[2]=et,w[3]=Pe,D.clearBufferiv(D.COLOR,0,w))}else H|=D.COLOR_BUFFER_BIT}O&&(H|=D.DEPTH_BUFFER_BIT,this.state.buffers.depth.setMask(!0)),$&&(H|=D.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),H!==0&&D.clear(H)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.setNodesHandler=function(b){b.setRenderer(this),L=b},this.dispose=function(){n.removeEventListener("webglcontextlost",Et,!1),n.removeEventListener("webglcontextrestored",mt,!1),n.removeEventListener("webglcontextcreationerror",ei,!1),Ke.dispose(),ye.dispose(),xe.dispose(),V.dispose(),ce.dispose(),ne.dispose(),Ee.dispose(),re.dispose(),ge.dispose(),Ne.dispose(),Ne.removeEventListener("sessionstart",Rh),Ne.removeEventListener("sessionend",Nh),_r.stop()};function Et(b){b.preventDefault(),em("WebGLRenderer: Context Lost."),A=!0}function mt(){em("WebGLRenderer: Context Restored."),A=!1;const b=F.autoReset,O=Ge.enabled,$=Ge.autoUpdate,H=Ge.needsUpdate,W=Ge.type;Le(),F.autoReset=b,Ge.enabled=O,Ge.autoUpdate=$,Ge.needsUpdate=H,Ge.type=W}function ei(b){lt("WebGLRenderer: A WebGL context could not be created. Reason: ",b.statusMessage)}function ti(b){const O=b.target;O.removeEventListener("dispose",ti),fv(O)}function fv(b){hv(b),V.remove(b)}function hv(b){const O=V.get(b).programs;O!==void 0&&(O.forEach(function($){ge.releaseProgram($)}),b.isShaderMaterial&&ge.releaseShaderCache(b))}this.renderBufferDirect=function(b,O,$,H,W,we){O===null&&(O=be);const Ce=W.isMesh&&W.matrixWorld.determinantAffine()<0,Me=gv(b,O,$,H,W);S.setMaterial(H,Ce);let Pe=$.index,Ie=1;if(H.wireframe===!0){if(Pe=J.getWireframeAttribute($),Pe===void 0)return;Ie=2}const Ze=$.drawRange,et=$.attributes.position;let Fe=Ze.start*Ie,ft=(Ze.start+Ze.count)*Ie;we!==null&&(Fe=Math.max(Fe,we.start*Ie),ft=Math.min(ft,(we.start+we.count)*Ie)),Pe!==null?(Fe=Math.max(Fe,0),ft=Math.min(ft,Pe.count)):et!=null&&(Fe=Math.max(Fe,0),ft=Math.min(ft,et.count));const Rt=ft-Fe;if(Rt<0||Rt===1/0)return;Ee.setup(W,H,Me,$,Pe);let Tt,ht=me;if(Pe!==null&&(Tt=fe.get(Pe),ht=te,ht.setIndex(Tt)),W.isMesh)H.wireframe===!0?(S.setLineWidth(H.wireframeLinewidth*ze()),ht.setMode(D.LINES)):ht.setMode(D.TRIANGLES);else if(W.isLine){let $t=H.linewidth;$t===void 0&&($t=1),S.setLineWidth($t*ze()),W.isLineSegments?ht.setMode(D.LINES):W.isLineLoop?ht.setMode(D.LINE_LOOP):ht.setMode(D.LINE_STRIP)}else W.isPoints?ht.setMode(D.POINTS):W.isSprite&&ht.setMode(D.TRIANGLES);if(W.isBatchedMesh)if(de.get("WEBGL_multi_draw"))ht.renderMultiDraw(W._multiDrawStarts,W._multiDrawCounts,W._multiDrawCount);else{const $t=W._multiDrawStarts,Ae=W._multiDrawCounts,xn=W._multiDrawCount,ot=Pe?fe.get(Pe).bytesPerElement:1,An=V.get(H).currentProgram.getUniforms();for(let ni=0;ni<xn;ni++)An.setValue(D,"_gl_DrawID",ni),ht.render($t[ni]/ot,Ae[ni])}else if(W.isInstancedMesh)ht.renderInstances(Fe,Rt,W.count);else if($.isInstancedBufferGeometry){const $t=$._maxInstanceCount!==void 0?$._maxInstanceCount:1/0,Ae=Math.min($.instanceCount,$t);ht.renderInstances(Fe,Rt,Ae)}else ht.render(Fe,Rt)};function Ch(b,O,$){b.transparent===!0&&b.side===ci&&b.forceSinglePass===!1?(b.side=mn,b.needsUpdate=!0,co(b,O,$),b.side=pr,b.needsUpdate=!0,co(b,O,$),b.side=ci):co(b,O,$)}this.compile=function(b,O,$=null){$===null&&($=b),T=xe.get($),T.init(O),_.push(T),$.traverseVisible(function(W){W.isLight&&W.layers.test(O.layers)&&(T.pushLight(W),W.castShadow&&T.pushShadow(W))}),b!==$&&b.traverseVisible(function(W){W.isLight&&W.layers.test(O.layers)&&(T.pushLight(W),W.castShadow&&T.pushShadow(W))}),T.setupLights();const H=new Set;return b.traverse(function(W){if(!(W.isMesh||W.isPoints||W.isLine||W.isSprite))return;const we=W.material;if(we)if(Array.isArray(we))for(let Ce=0;Ce<we.length;Ce++){const Me=we[Ce];Ch(Me,$,W),H.add(Me)}else Ch(we,$,W),H.add(we)}),T=_.pop(),H},this.compileAsync=function(b,O,$=null){const H=this.compile(b,O,$);return new Promise(W=>{function we(){if(H.forEach(function(Ce){V.get(Ce).currentProgram.isReady()&&H.delete(Ce)}),H.size===0){W(b);return}setTimeout(we,10)}de.get("KHR_parallel_shader_compile")!==null?we():setTimeout(we,10)})};let _c=null;function pv(b){_c&&_c(b)}function Rh(){_r.stop()}function Nh(){_r.start()}const _r=new $x;_r.setAnimationLoop(pv),typeof self<"u"&&_r.setContext(self),this.setAnimationLoop=function(b){_c=b,Ne.setAnimationLoop(b),b===null?_r.stop():_r.start()},Ne.addEventListener("sessionstart",Rh),Ne.addEventListener("sessionend",Nh),this.render=function(b,O){if(O!==void 0&&O.isCamera!==!0){lt("WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(A===!0)return;L!==null&&L.renderStart(b,O);const $=Ne.enabled===!0&&Ne.isPresenting===!0,H=R!==null&&(U===null||$)&&R.begin(P,U);if(b.matrixWorldAutoUpdate===!0&&b.updateMatrixWorld(),O.parent===null&&O.matrixWorldAutoUpdate===!0&&O.updateMatrixWorld(),Ne.enabled===!0&&Ne.isPresenting===!0&&(R===null||R.isCompositing()===!1)&&(Ne.cameraAutoUpdate===!0&&Ne.updateCamera(O),O=Ne.getCamera()),b.isScene===!0&&b.onBeforeRender(P,b,O,U),T=xe.get(b,_.length),T.init(O),T.state.textureUnits=Y.getTextureUnits(),_.push(T),ke.multiplyMatrices(O.projectionMatrix,O.matrixWorldInverse),qe.setFromProjectionMatrix(ke,di,O.reversedDepth),pe=this.localClippingEnabled,q=Be.init(this.clippingPlanes,pe),E=ye.get(b,C.length),E.init(),C.push(E),Ne.enabled===!0&&Ne.isPresenting===!0){const Ce=P.xr.getDepthSensingMesh();Ce!==null&&yc(Ce,O,-1/0,P.sortObjects)}yc(b,O,0,P.sortObjects),E.finish(),P.sortObjects===!0&&E.sort(he,Te,O.reversedDepth),at=Ne.enabled===!1||Ne.isPresenting===!1||Ne.hasDepthSensing()===!1,at&&Ke.addToRenderList(E,b),this.info.render.frame++,this.info.autoReset===!0&&this.info.reset(),q===!0&&Be.beginShadows();const W=T.state.shadowsArray;if(Ge.render(W,b,O),q===!0&&Be.endShadows(),(H&&R.hasRenderPass())===!1){const Ce=E.opaque,Me=E.transmissive;if(T.setupLights(),O.isArrayCamera){const Pe=O.cameras;if(Me.length>0)for(let Ie=0,Ze=Pe.length;Ie<Ze;Ie++){const et=Pe[Ie];Lh(Ce,Me,b,et)}at&&Ke.render(b);for(let Ie=0,Ze=Pe.length;Ie<Ze;Ie++){const et=Pe[Ie];Ph(E,b,et,et.viewport)}}else Me.length>0&&Lh(Ce,Me,b,O),at&&Ke.render(b),Ph(E,b,O)}U!==null&&B===0&&(Y.updateMultisampleRenderTarget(U),Y.updateRenderTargetMipmap(U)),H&&R.end(P),b.isScene===!0&&b.onAfterRender(P,b,O),Ee.resetDefaultState(),X=-1,ee=null,_.pop(),_.length>0?(T=_[_.length-1],Y.setTextureUnits(T.state.textureUnits),q===!0&&Be.setGlobalState(P.clippingPlanes,T.state.camera)):T=null,C.pop(),C.length>0?E=C[C.length-1]:E=null,L!==null&&L.renderEnd()};function yc(b,O,$,H){if(b.visible===!1)return;if(b.layers.test(O.layers)){if(b.isGroup)$=b.renderOrder;else if(b.isLOD)b.autoUpdate===!0&&b.update(O);else if(b.isLightProbeGrid)T.pushLightProbeGrid(b);else if(b.isLight)T.pushLight(b),b.castShadow&&T.pushShadow(b);else if(b.isSprite){if(!b.frustumCulled||qe.intersectsSprite(b)){H&&$e.setFromMatrixPosition(b.matrixWorld).applyMatrix4(ke);const Ce=ne.update(b),Me=b.material;Me.visible&&E.push(b,Ce,Me,$,$e.z,null)}}else if((b.isMesh||b.isLine||b.isPoints)&&(!b.frustumCulled||qe.intersectsObject(b))){const Ce=ne.update(b),Me=b.material;if(H&&(b.boundingSphere!==void 0?(b.boundingSphere===null&&b.computeBoundingSphere(),$e.copy(b.boundingSphere.center)):(Ce.boundingSphere===null&&Ce.computeBoundingSphere(),$e.copy(Ce.boundingSphere.center)),$e.applyMatrix4(b.matrixWorld).applyMatrix4(ke)),Array.isArray(Me)){const Pe=Ce.groups;for(let Ie=0,Ze=Pe.length;Ie<Ze;Ie++){const et=Pe[Ie],Fe=Me[et.materialIndex];Fe&&Fe.visible&&E.push(b,Ce,Fe,$,$e.z,et)}}else Me.visible&&E.push(b,Ce,Me,$,$e.z,null)}}const we=b.children;for(let Ce=0,Me=we.length;Ce<Me;Ce++)yc(we[Ce],O,$,H)}function Ph(b,O,$,H){const{opaque:W,transmissive:we,transparent:Ce}=b;T.setupLightsView($),q===!0&&Be.setGlobalState(P.clippingPlanes,$),H&&S.viewport(ie.copy(H)),W.length>0&&lo(W,O,$),we.length>0&&lo(we,O,$),Ce.length>0&&lo(Ce,O,$),S.buffers.depth.setTest(!0),S.buffers.depth.setMask(!0),S.buffers.color.setMask(!0),S.setPolygonOffset(!1)}function Lh(b,O,$,H){if(($.isScene===!0?$.overrideMaterial:null)!==null)return;if(T.state.transmissionRenderTarget[H.id]===void 0){const Fe=de.has("EXT_color_buffer_half_float")||de.has("EXT_color_buffer_float");T.state.transmissionRenderTarget[H.id]=new mi(1,1,{generateMipmaps:!0,type:Fe?Ui:In,minFilter:Dr,samples:Math.max(4,N.samples),stencilBuffer:s,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:rt.workingColorSpace})}const we=T.state.transmissionRenderTarget[H.id],Ce=H.viewport||ie;we.setSize(Ce.z*P.transmissionResolutionScale,Ce.w*P.transmissionResolutionScale);const Me=P.getRenderTarget(),Pe=P.getActiveCubeFace(),Ie=P.getActiveMipmapLevel();P.setRenderTarget(we),P.getClearColor(Oe),He=P.getClearAlpha(),He<1&&P.setClearColor(16777215,.5),P.clear(),at&&Ke.render($);const Ze=P.toneMapping;P.toneMapping=pi;const et=H.viewport;if(H.viewport!==void 0&&(H.viewport=void 0),T.setupLightsView(H),q===!0&&Be.setGlobalState(P.clippingPlanes,H),lo(b,$,H),Y.updateMultisampleRenderTarget(we),Y.updateRenderTargetMipmap(we),de.has("WEBGL_multisampled_render_to_texture")===!1){let Fe=!1;for(let ft=0,Rt=O.length;ft<Rt;ft++){const Tt=O[ft],{object:ht,geometry:$t,material:Ae,group:xn}=Tt;if(Ae.side===ci&&ht.layers.test(H.layers)){const ot=Ae.side;Ae.side=mn,Ae.needsUpdate=!0,Dh(ht,$,H,$t,Ae,xn),Ae.side=ot,Ae.needsUpdate=!0,Fe=!0}}Fe===!0&&(Y.updateMultisampleRenderTarget(we),Y.updateRenderTargetMipmap(we))}P.setRenderTarget(Me,Pe,Ie),P.setClearColor(Oe,He),et!==void 0&&(H.viewport=et),P.toneMapping=Ze}function lo(b,O,$){const H=O.isScene===!0?O.overrideMaterial:null;for(let W=0,we=b.length;W<we;W++){const Ce=b[W],{object:Me,geometry:Pe,group:Ie}=Ce;let Ze=Ce.material;Ze.allowOverride===!0&&H!==null&&(Ze=H),Me.layers.test($.layers)&&Dh(Me,O,$,Pe,Ze,Ie)}}function Dh(b,O,$,H,W,we){b.onBeforeRender(P,O,$,H,W,we),b.modelViewMatrix.multiplyMatrices($.matrixWorldInverse,b.matrixWorld),b.normalMatrix.getNormalMatrix(b.modelViewMatrix),W.onBeforeRender(P,O,$,H,b,we),W.transparent===!0&&W.side===ci&&W.forceSinglePass===!1?(W.side=mn,W.needsUpdate=!0,P.renderBufferDirect($,O,H,W,b,we),W.side=pr,W.needsUpdate=!0,P.renderBufferDirect($,O,H,W,b,we),W.side=ci):P.renderBufferDirect($,O,H,W,b,we),b.onAfterRender(P,O,$,H,W,we)}function co(b,O,$){O.isScene!==!0&&(O=be);const H=V.get(b),W=T.state.lights,we=T.state.shadowsArray,Ce=W.state.version,Me=ge.getParameters(b,W.state,we,O,$,T.state.lightProbeGridArray),Pe=ge.getProgramCacheKey(Me);let Ie=H.programs;H.environment=b.isMeshStandardMaterial||b.isMeshLambertMaterial||b.isMeshPhongMaterial?O.environment:null,H.fog=O.fog;const Ze=b.isMeshStandardMaterial||b.isMeshLambertMaterial&&!b.envMap||b.isMeshPhongMaterial&&!b.envMap;H.envMap=ce.get(b.envMap||H.environment,Ze),H.envMapRotation=H.environment!==null&&b.envMap===null?O.environmentRotation:b.envMapRotation,Ie===void 0&&(b.addEventListener("dispose",ti),Ie=new Map,H.programs=Ie);let et=Ie.get(Pe);if(et!==void 0){if(H.currentProgram===et&&H.lightsStateVersion===Ce)return Uh(b,Me),et}else Me.uniforms=ge.getUniforms(b),L!==null&&b.isNodeMaterial&&L.build(b,$,Me),b.onBeforeCompile(Me,P),et=ge.acquireProgram(Me,Pe),Ie.set(Pe,et),H.uniforms=Me.uniforms;const Fe=H.uniforms;return(!b.isShaderMaterial&&!b.isRawShaderMaterial||b.clipping===!0)&&(Fe.clippingPlanes=Be.uniform),Uh(b,Me),H.needsLights=vv(b),H.lightsStateVersion=Ce,H.needsLights&&(Fe.ambientLightColor.value=W.state.ambient,Fe.lightProbe.value=W.state.probe,Fe.directionalLights.value=W.state.directional,Fe.directionalLightShadows.value=W.state.directionalShadow,Fe.spotLights.value=W.state.spot,Fe.spotLightShadows.value=W.state.spotShadow,Fe.rectAreaLights.value=W.state.rectArea,Fe.ltc_1.value=W.state.rectAreaLTC1,Fe.ltc_2.value=W.state.rectAreaLTC2,Fe.pointLights.value=W.state.point,Fe.pointLightShadows.value=W.state.pointShadow,Fe.hemisphereLights.value=W.state.hemi,Fe.directionalShadowMatrix.value=W.state.directionalShadowMatrix,Fe.spotLightMatrix.value=W.state.spotLightMatrix,Fe.spotLightMap.value=W.state.spotLightMap,Fe.pointShadowMatrix.value=W.state.pointShadowMatrix),H.lightProbeGrid=T.state.lightProbeGridArray.length>0,H.currentProgram=et,H.uniformsList=null,et}function Ih(b){if(b.uniformsList===null){const O=b.currentProgram.getUniforms();b.uniformsList=xl.seqWithValue(O.seq,b.uniforms)}return b.uniformsList}function Uh(b,O){const $=V.get(b);$.outputColorSpace=O.outputColorSpace,$.batching=O.batching,$.batchingColor=O.batchingColor,$.instancing=O.instancing,$.instancingColor=O.instancingColor,$.instancingMorph=O.instancingMorph,$.skinning=O.skinning,$.morphTargets=O.morphTargets,$.morphNormals=O.morphNormals,$.morphColors=O.morphColors,$.morphTargetsCount=O.morphTargetsCount,$.numClippingPlanes=O.numClippingPlanes,$.numIntersection=O.numClipIntersection,$.vertexAlphas=O.vertexAlphas,$.vertexTangents=O.vertexTangents,$.toneMapping=O.toneMapping}function mv(b,O){if(b.length===0)return null;if(b.length===1)return b[0].texture!==null?b[0]:null;M.setFromMatrixPosition(O.matrixWorld);for(let $=0,H=b.length;$<H;$++){const W=b[$];if(W.texture!==null&&W.boundingBox.containsPoint(M))return W}return null}function gv(b,O,$,H,W){O.isScene!==!0&&(O=be),Y.resetTextureUnits();const we=O.fog,Ce=H.isMeshStandardMaterial||H.isMeshLambertMaterial||H.isMeshPhongMaterial?O.environment:null,Me=U===null?P.outputColorSpace:U.isXRRenderTarget===!0?U.texture.colorSpace:rt.workingColorSpace,Pe=H.isMeshStandardMaterial||H.isMeshLambertMaterial&&!H.envMap||H.isMeshPhongMaterial&&!H.envMap,Ie=ce.get(H.envMap||Ce,Pe),Ze=H.vertexColors===!0&&!!$.attributes.color&&$.attributes.color.itemSize===4,et=!!$.attributes.tangent&&(!!H.normalMap||H.anisotropy>0),Fe=!!$.morphAttributes.position,ft=!!$.morphAttributes.normal,Rt=!!$.morphAttributes.color;let Tt=pi;H.toneMapped&&(U===null||U.isXRRenderTarget===!0)&&(Tt=P.toneMapping);const ht=$.morphAttributes.position||$.morphAttributes.normal||$.morphAttributes.color,$t=ht!==void 0?ht.length:0,Ae=V.get(H),xn=T.state.lights;if(q===!0&&(pe===!0||b!==ee)){const gt=b===ee&&H.id===X;Be.setState(H,b,gt)}let ot=!1;H.version===Ae.__version?(Ae.needsLights&&Ae.lightsStateVersion!==xn.state.version||Ae.outputColorSpace!==Me||W.isBatchedMesh&&Ae.batching===!1||!W.isBatchedMesh&&Ae.batching===!0||W.isBatchedMesh&&Ae.batchingColor===!0&&W.colorTexture===null||W.isBatchedMesh&&Ae.batchingColor===!1&&W.colorTexture!==null||W.isInstancedMesh&&Ae.instancing===!1||!W.isInstancedMesh&&Ae.instancing===!0||W.isSkinnedMesh&&Ae.skinning===!1||!W.isSkinnedMesh&&Ae.skinning===!0||W.isInstancedMesh&&Ae.instancingColor===!0&&W.instanceColor===null||W.isInstancedMesh&&Ae.instancingColor===!1&&W.instanceColor!==null||W.isInstancedMesh&&Ae.instancingMorph===!0&&W.morphTexture===null||W.isInstancedMesh&&Ae.instancingMorph===!1&&W.morphTexture!==null||Ae.envMap!==Ie||H.fog===!0&&Ae.fog!==we||Ae.numClippingPlanes!==void 0&&(Ae.numClippingPlanes!==Be.numPlanes||Ae.numIntersection!==Be.numIntersection)||Ae.vertexAlphas!==Ze||Ae.vertexTangents!==et||Ae.morphTargets!==Fe||Ae.morphNormals!==ft||Ae.morphColors!==Rt||Ae.toneMapping!==Tt||Ae.morphTargetsCount!==$t||!!Ae.lightProbeGrid!=T.state.lightProbeGridArray.length>0)&&(ot=!0):(ot=!0,Ae.__version=H.version);let An=Ae.currentProgram;ot===!0&&(An=co(H,O,W),L&&H.isNodeMaterial&&L.onUpdateProgram(H,An,Ae));let ni=!1,Bi=!1,Yr=!1;const pt=An.getUniforms(),Nt=Ae.uniforms;if(S.useProgram(An.program)&&(ni=!0,Bi=!0,Yr=!0),H.id!==X&&(X=H.id,Bi=!0),Ae.needsLights){const gt=mv(T.state.lightProbeGridArray,W);Ae.lightProbeGrid!==gt&&(Ae.lightProbeGrid=gt,Bi=!0)}if(ni||ee!==b){S.buffers.depth.getReversed()&&b.reversedDepth!==!0&&(b._reversedDepth=!0,b.updateProjectionMatrix()),pt.setValue(D,"projectionMatrix",b.projectionMatrix),pt.setValue(D,"viewMatrix",b.matrixWorldInverse);const Vi=pt.map.cameraPosition;Vi!==void 0&&Vi.setValue(D,je.setFromMatrixPosition(b.matrixWorld)),N.logarithmicDepthBuffer&&pt.setValue(D,"logDepthBufFC",2/(Math.log(b.far+1)/Math.LN2)),(H.isMeshPhongMaterial||H.isMeshToonMaterial||H.isMeshLambertMaterial||H.isMeshBasicMaterial||H.isMeshStandardMaterial||H.isShaderMaterial)&&pt.setValue(D,"isOrthographic",b.isOrthographicCamera===!0),ee!==b&&(ee=b,Bi=!0,Yr=!0)}if(Ae.needsLights&&(xn.state.directionalShadowMap.length>0&&pt.setValue(D,"directionalShadowMap",xn.state.directionalShadowMap,Y),xn.state.spotShadowMap.length>0&&pt.setValue(D,"spotShadowMap",xn.state.spotShadowMap,Y),xn.state.pointShadowMap.length>0&&pt.setValue(D,"pointShadowMap",xn.state.pointShadowMap,Y)),W.isSkinnedMesh){pt.setOptional(D,W,"bindMatrix"),pt.setOptional(D,W,"bindMatrixInverse");const gt=W.skeleton;gt&&(gt.boneTexture===null&&gt.computeBoneTexture(),pt.setValue(D,"boneTexture",gt.boneTexture,Y))}W.isBatchedMesh&&(pt.setOptional(D,W,"batchingTexture"),pt.setValue(D,"batchingTexture",W._matricesTexture,Y),pt.setOptional(D,W,"batchingIdTexture"),pt.setValue(D,"batchingIdTexture",W._indirectTexture,Y),pt.setOptional(D,W,"batchingColorTexture"),W._colorsTexture!==null&&pt.setValue(D,"batchingColorTexture",W._colorsTexture,Y));const zi=$.morphAttributes;if((zi.position!==void 0||zi.normal!==void 0||zi.color!==void 0)&&I.update(W,$,An),(Bi||Ae.receiveShadow!==W.receiveShadow)&&(Ae.receiveShadow=W.receiveShadow,pt.setValue(D,"receiveShadow",W.receiveShadow)),(H.isMeshStandardMaterial||H.isMeshLambertMaterial||H.isMeshPhongMaterial)&&H.envMap===null&&O.environment!==null&&(Nt.envMapIntensity.value=O.environmentIntensity),Nt.dfgLUT!==void 0&&(Nt.dfgLUT.value=_b()),Bi){if(pt.setValue(D,"toneMappingExposure",P.toneMappingExposure),Ae.needsLights&&xv(Nt,Yr),we&&H.fog===!0&&De.refreshFogUniforms(Nt,we),De.refreshMaterialUniforms(Nt,H,se,ae,T.state.transmissionRenderTarget[b.id]),Ae.needsLights&&Ae.lightProbeGrid){const gt=Ae.lightProbeGrid;Nt.probesSH.value=gt.texture,Nt.probesMin.value.copy(gt.boundingBox.min),Nt.probesMax.value.copy(gt.boundingBox.max),Nt.probesResolution.value.copy(gt.resolution)}xl.upload(D,Ih(Ae),Nt,Y)}if(H.isShaderMaterial&&H.uniformsNeedUpdate===!0&&(xl.upload(D,Ih(Ae),Nt,Y),H.uniformsNeedUpdate=!1),H.isSpriteMaterial&&pt.setValue(D,"center",W.center),pt.setValue(D,"modelViewMatrix",W.modelViewMatrix),pt.setValue(D,"normalMatrix",W.normalMatrix),pt.setValue(D,"modelMatrix",W.matrixWorld),H.uniformsGroups!==void 0){const gt=H.uniformsGroups;for(let Vi=0,Kr=gt.length;Vi<Kr;Vi++){const Fh=gt[Vi];re.update(Fh,An),re.bind(Fh,An)}}return An}function xv(b,O){b.ambientLightColor.needsUpdate=O,b.lightProbe.needsUpdate=O,b.directionalLights.needsUpdate=O,b.directionalLightShadows.needsUpdate=O,b.pointLights.needsUpdate=O,b.pointLightShadows.needsUpdate=O,b.spotLights.needsUpdate=O,b.spotLightShadows.needsUpdate=O,b.rectAreaLights.needsUpdate=O,b.hemisphereLights.needsUpdate=O}function vv(b){return b.isMeshLambertMaterial||b.isMeshToonMaterial||b.isMeshPhongMaterial||b.isMeshStandardMaterial||b.isShadowMaterial||b.isShaderMaterial&&b.lights===!0}this.getActiveCubeFace=function(){return K},this.getActiveMipmapLevel=function(){return B},this.getRenderTarget=function(){return U},this.setRenderTargetTextures=function(b,O,$){const H=V.get(b);H.__autoAllocateDepthBuffer=b.resolveDepthBuffer===!1,H.__autoAllocateDepthBuffer===!1&&(H.__useRenderToTexture=!1),V.get(b.texture).__webglTexture=O,V.get(b.depthTexture).__webglTexture=H.__autoAllocateDepthBuffer?void 0:$,H.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(b,O){const $=V.get(b);$.__webglFramebuffer=O,$.__useDefaultFramebuffer=O===void 0},this.setRenderTarget=function(b,O=0,$=0){U=b,K=O,B=$;let H=null,W=!1,we=!1;if(b){const Me=V.get(b);if(Me.__useDefaultFramebuffer!==void 0){S.bindFramebuffer(D.FRAMEBUFFER,Me.__webglFramebuffer),ie.copy(b.viewport),oe.copy(b.scissor),Ve=b.scissorTest,S.viewport(ie),S.scissor(oe),S.setScissorTest(Ve),X=-1;return}else if(Me.__webglFramebuffer===void 0)Y.setupRenderTarget(b);else if(Me.__hasExternalTextures)Y.rebindTextures(b,V.get(b.texture).__webglTexture,V.get(b.depthTexture).__webglTexture);else if(b.depthBuffer){const Ze=b.depthTexture;if(Me.__boundDepthTexture!==Ze){if(Ze!==null&&V.has(Ze)&&(b.width!==Ze.image.width||b.height!==Ze.image.height))throw new Error("THREE.WebGLRenderer: Attached DepthTexture is initialized to the incorrect size.");Y.setupDepthRenderbuffer(b)}}const Pe=b.texture;(Pe.isData3DTexture||Pe.isDataArrayTexture||Pe.isCompressedArrayTexture)&&(we=!0);const Ie=V.get(b).__webglFramebuffer;b.isWebGLCubeRenderTarget?(Array.isArray(Ie[O])?H=Ie[O][$]:H=Ie[O],W=!0):b.samples>0&&Y.useMultisampledRTT(b)===!1?H=V.get(b).__webglMultisampledFramebuffer:Array.isArray(Ie)?H=Ie[$]:H=Ie,ie.copy(b.viewport),oe.copy(b.scissor),Ve=b.scissorTest}else ie.copy(_e).multiplyScalar(se).floor(),oe.copy(Qe).multiplyScalar(se).floor(),Ve=Ue;if($!==0&&(H=G),S.bindFramebuffer(D.FRAMEBUFFER,H)&&S.drawBuffers(b,H),S.viewport(ie),S.scissor(oe),S.setScissorTest(Ve),W){const Me=V.get(b.texture);D.framebufferTexture2D(D.FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_CUBE_MAP_POSITIVE_X+O,Me.__webglTexture,$)}else if(we){const Me=O;for(let Pe=0;Pe<b.textures.length;Pe++){const Ie=V.get(b.textures[Pe]);D.framebufferTextureLayer(D.FRAMEBUFFER,D.COLOR_ATTACHMENT0+Pe,Ie.__webglTexture,$,Me)}}else if(b!==null&&$!==0){const Me=V.get(b.texture);D.framebufferTexture2D(D.FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_2D,Me.__webglTexture,$)}X=-1},this.readRenderTargetPixels=function(b,O,$,H,W,we,Ce,Me=0){if(!(b&&b.isWebGLRenderTarget)){lt("WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let Pe=V.get(b).__webglFramebuffer;if(b.isWebGLCubeRenderTarget&&Ce!==void 0&&(Pe=Pe[Ce]),Pe){S.bindFramebuffer(D.FRAMEBUFFER,Pe);try{const Ie=b.textures[Me],Ze=Ie.format,et=Ie.type;if(b.textures.length>1&&D.readBuffer(D.COLOR_ATTACHMENT0+Me),!N.textureFormatReadable(Ze)){lt("WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!N.textureTypeReadable(et)){lt("WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}O>=0&&O<=b.width-H&&$>=0&&$<=b.height-W&&D.readPixels(O,$,H,W,ve.convert(Ze),ve.convert(et),we)}finally{const Ie=U!==null?V.get(U).__webglFramebuffer:null;S.bindFramebuffer(D.FRAMEBUFFER,Ie)}}},this.readRenderTargetPixelsAsync=async function(b,O,$,H,W,we,Ce,Me=0){if(!(b&&b.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let Pe=V.get(b).__webglFramebuffer;if(b.isWebGLCubeRenderTarget&&Ce!==void 0&&(Pe=Pe[Ce]),Pe)if(O>=0&&O<=b.width-H&&$>=0&&$<=b.height-W){S.bindFramebuffer(D.FRAMEBUFFER,Pe);const Ie=b.textures[Me],Ze=Ie.format,et=Ie.type;if(b.textures.length>1&&D.readBuffer(D.COLOR_ATTACHMENT0+Me),!N.textureFormatReadable(Ze))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!N.textureTypeReadable(et))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");const Fe=D.createBuffer();D.bindBuffer(D.PIXEL_PACK_BUFFER,Fe),D.bufferData(D.PIXEL_PACK_BUFFER,we.byteLength,D.STREAM_READ),D.readPixels(O,$,H,W,ve.convert(Ze),ve.convert(et),0);const ft=U!==null?V.get(U).__webglFramebuffer:null;S.bindFramebuffer(D.FRAMEBUFFER,ft);const Rt=D.fenceSync(D.SYNC_GPU_COMMANDS_COMPLETE,0);return D.flush(),await AS(D,Rt,4),D.bindBuffer(D.PIXEL_PACK_BUFFER,Fe),D.getBufferSubData(D.PIXEL_PACK_BUFFER,0,we),D.deleteBuffer(Fe),D.deleteSync(Rt),we}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(b,O=null,$=0){const H=Math.pow(2,-$),W=Math.floor(b.image.width*H),we=Math.floor(b.image.height*H),Ce=O!==null?O.x:0,Me=O!==null?O.y:0;Y.setTexture2D(b,0),D.copyTexSubImage2D(D.TEXTURE_2D,$,0,0,Ce,Me,W,we),S.unbindTexture()},this.copyTextureToTexture=function(b,O,$=null,H=null,W=0,we=0){let Ce,Me,Pe,Ie,Ze,et,Fe,ft,Rt;const Tt=b.isCompressedTexture?b.mipmaps[we]:b.image;if($!==null)Ce=$.max.x-$.min.x,Me=$.max.y-$.min.y,Pe=$.isBox3?$.max.z-$.min.z:1,Ie=$.min.x,Ze=$.min.y,et=$.isBox3?$.min.z:0;else{const Nt=Math.pow(2,-W);Ce=Math.floor(Tt.width*Nt),Me=Math.floor(Tt.height*Nt),b.isDataArrayTexture?Pe=Tt.depth:b.isData3DTexture?Pe=Math.floor(Tt.depth*Nt):Pe=1,Ie=0,Ze=0,et=0}H!==null?(Fe=H.x,ft=H.y,Rt=H.z):(Fe=0,ft=0,Rt=0);const ht=ve.convert(O.format),$t=ve.convert(O.type);let Ae;O.isData3DTexture?(Y.setTexture3D(O,0),Ae=D.TEXTURE_3D):O.isDataArrayTexture||O.isCompressedArrayTexture?(Y.setTexture2DArray(O,0),Ae=D.TEXTURE_2D_ARRAY):(Y.setTexture2D(O,0),Ae=D.TEXTURE_2D),S.activeTexture(D.TEXTURE0),S.pixelStorei(D.UNPACK_FLIP_Y_WEBGL,O.flipY),S.pixelStorei(D.UNPACK_PREMULTIPLY_ALPHA_WEBGL,O.premultiplyAlpha),S.pixelStorei(D.UNPACK_ALIGNMENT,O.unpackAlignment);const xn=S.getParameter(D.UNPACK_ROW_LENGTH),ot=S.getParameter(D.UNPACK_IMAGE_HEIGHT),An=S.getParameter(D.UNPACK_SKIP_PIXELS),ni=S.getParameter(D.UNPACK_SKIP_ROWS),Bi=S.getParameter(D.UNPACK_SKIP_IMAGES);S.pixelStorei(D.UNPACK_ROW_LENGTH,Tt.width),S.pixelStorei(D.UNPACK_IMAGE_HEIGHT,Tt.height),S.pixelStorei(D.UNPACK_SKIP_PIXELS,Ie),S.pixelStorei(D.UNPACK_SKIP_ROWS,Ze),S.pixelStorei(D.UNPACK_SKIP_IMAGES,et);const Yr=b.isDataArrayTexture||b.isData3DTexture,pt=O.isDataArrayTexture||O.isData3DTexture;if(b.isDepthTexture){const Nt=V.get(b),zi=V.get(O),gt=V.get(Nt.__renderTarget),Vi=V.get(zi.__renderTarget);S.bindFramebuffer(D.READ_FRAMEBUFFER,gt.__webglFramebuffer),S.bindFramebuffer(D.DRAW_FRAMEBUFFER,Vi.__webglFramebuffer);for(let Kr=0;Kr<Pe;Kr++)Yr&&(D.framebufferTextureLayer(D.READ_FRAMEBUFFER,D.COLOR_ATTACHMENT0,V.get(b).__webglTexture,W,et+Kr),D.framebufferTextureLayer(D.DRAW_FRAMEBUFFER,D.COLOR_ATTACHMENT0,V.get(O).__webglTexture,we,Rt+Kr)),D.blitFramebuffer(Ie,Ze,Ce,Me,Fe,ft,Ce,Me,D.DEPTH_BUFFER_BIT,D.NEAREST);S.bindFramebuffer(D.READ_FRAMEBUFFER,null),S.bindFramebuffer(D.DRAW_FRAMEBUFFER,null)}else if(W!==0||b.isRenderTargetTexture||V.has(b)){const Nt=V.get(b),zi=V.get(O);S.bindFramebuffer(D.READ_FRAMEBUFFER,j),S.bindFramebuffer(D.DRAW_FRAMEBUFFER,k);for(let gt=0;gt<Pe;gt++)Yr?D.framebufferTextureLayer(D.READ_FRAMEBUFFER,D.COLOR_ATTACHMENT0,Nt.__webglTexture,W,et+gt):D.framebufferTexture2D(D.READ_FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_2D,Nt.__webglTexture,W),pt?D.framebufferTextureLayer(D.DRAW_FRAMEBUFFER,D.COLOR_ATTACHMENT0,zi.__webglTexture,we,Rt+gt):D.framebufferTexture2D(D.DRAW_FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_2D,zi.__webglTexture,we),W!==0?D.blitFramebuffer(Ie,Ze,Ce,Me,Fe,ft,Ce,Me,D.COLOR_BUFFER_BIT,D.NEAREST):pt?D.copyTexSubImage3D(Ae,we,Fe,ft,Rt+gt,Ie,Ze,Ce,Me):D.copyTexSubImage2D(Ae,we,Fe,ft,Ie,Ze,Ce,Me);S.bindFramebuffer(D.READ_FRAMEBUFFER,null),S.bindFramebuffer(D.DRAW_FRAMEBUFFER,null)}else pt?b.isDataTexture||b.isData3DTexture?D.texSubImage3D(Ae,we,Fe,ft,Rt,Ce,Me,Pe,ht,$t,Tt.data):O.isCompressedArrayTexture?D.compressedTexSubImage3D(Ae,we,Fe,ft,Rt,Ce,Me,Pe,ht,Tt.data):D.texSubImage3D(Ae,we,Fe,ft,Rt,Ce,Me,Pe,ht,$t,Tt):b.isDataTexture?D.texSubImage2D(D.TEXTURE_2D,we,Fe,ft,Ce,Me,ht,$t,Tt.data):b.isCompressedTexture?D.compressedTexSubImage2D(D.TEXTURE_2D,we,Fe,ft,Tt.width,Tt.height,ht,Tt.data):D.texSubImage2D(D.TEXTURE_2D,we,Fe,ft,Ce,Me,ht,$t,Tt);S.pixelStorei(D.UNPACK_ROW_LENGTH,xn),S.pixelStorei(D.UNPACK_IMAGE_HEIGHT,ot),S.pixelStorei(D.UNPACK_SKIP_PIXELS,An),S.pixelStorei(D.UNPACK_SKIP_ROWS,ni),S.pixelStorei(D.UNPACK_SKIP_IMAGES,Bi),we===0&&O.generateMipmaps&&D.generateMipmap(Ae),S.unbindTexture()},this.initRenderTarget=function(b){V.get(b).__webglFramebuffer===void 0&&Y.setupRenderTarget(b)},this.initTexture=function(b){b.isCubeTexture?Y.setTextureCube(b,0):b.isData3DTexture?Y.setTexture3D(b,0):b.isDataArrayTexture||b.isCompressedArrayTexture?Y.setTexture2DArray(b,0):Y.setTexture2D(b,0),S.unbindTexture()},this.resetState=function(){K=0,B=0,U=null,S.reset(),Ee.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return di}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const n=this.getContext();n.drawingBufferColorSpace=rt._getDrawingBufferColorSpace(e),n.unpackColorSpace=rt._getUnpackColorSpace()}}const Sb=({state:t,onClick:e})=>{const n=Q.useRef(null),i=Q.useRef(t);Q.useEffect(()=>{i.current=t},[t]),Q.useEffect(()=>{const a=n.current;if(!a)return;let o=window.innerWidth,c=window.innerHeight;const l=new r1,h=new Dn(48,o/c,.1,1e3);h.position.z=5;const f=new yb({alpha:!0,antialias:!0});f.setSize(o,c),f.setPixelRatio(Math.min(window.devicePixelRatio,2)),a.innerHTML="",a.appendChild(f.domElement);const u=3e3,p=new on,m=new Float32Array(u*3),y=new Float32Array(u*3),x=new Float32Array(u*3),d=1.7;for(let he=0;he<u;he++){const Te=Math.acos(-1+2*he/u),_e=Math.sqrt(u*Math.PI)*Te,Qe=d*Math.cos(_e)*Math.sin(Te),Ue=d*Math.sin(_e)*Math.sin(Te),qe=d*Math.cos(Te);m[he*3]=Qe,m[he*3+1]=Ue,m[he*3+2]=qe,y[he*3]=Qe,y[he*3+1]=Ue,y[he*3+2]=qe,x[he*3]=0,x[he*3+1]=.9,x[he*3+2]=1}p.setAttribute("position",new wn(m,3)),p.setAttribute("color",new wn(x,3));const v=new af({size:.045,vertexColors:!0,transparent:!0,opacity:.92,blending:Ar}),w=new xm(p,v);l.add(w);const M=700,E=new on,T=new Float32Array(M*3);for(let he=0;he<M;he++)T[he*3]=(Math.random()-.5)*24,T[he*3+1]=(Math.random()-.5)*24,T[he*3+2]=(Math.random()-.5)*18-4;E.setAttribute("position",new wn(T,3));const C=new af({size:.03,color:61695,transparent:!0,opacity:.4,blending:Ar}),_=new xm(E,C);l.add(_);const R=new _h(1.2,3),P=new La({color:54527,wireframe:!0,transparent:!0,opacity:.22,blending:Ar}),A=new kn(R,P);l.add(A);const L=new Sh(.7,32,32),G=new La({color:61695,transparent:!0,opacity:.6,blending:Ar}),j=new kn(L,G);l.add(j);const k=(he,Te,_e,Qe,Ue=.45)=>{const qe=new yh(he-.015,he+.015,128),q=new La({color:Te,side:ci,transparent:!0,opacity:Ue,blending:Ar}),pe=new kn(qe,q);return pe.rotation.x=_e,pe.rotation.y=Qe,pe},K=k(2.2,61695,Math.PI/3,.25,.5),B=k(2.5,10027263,-Math.PI/4,.4,.4),U=k(2.85,28915,Math.PI/6,-.3,.35);l.add(K),l.add(B),l.add(U);const X={idle:{core:new tt(54527),ring:new tt(28915),pR:0,pG:.88,pB:1},listening:{core:new tt(16711807),ring:new tt(11141375),pR:1,pG:.05,pB:.55},thinking:{core:new tt(16755200),ring:new tt(16729088),pR:1,pG:.72,pB:.05},speaking:{core:new tt(65416),ring:new tt(54527),pR:0,pG:1,pB:.55}};let ee=0,ie=0,oe=0,Ve=0;const Oe=he=>{const Te=he.clientX/window.innerWidth*2-1,_e=-(he.clientY/window.innerHeight)*2+1;ee=Te*.35,ie=_e*.35};window.addEventListener("mousemove",Oe);const He=()=>{o=window.innerWidth,c=window.innerHeight,h.aspect=o/c,h.updateProjectionMatrix(),f.setSize(o,c)};window.addEventListener("resize",He);let Z=new E1,ae;const se=()=>{ae=requestAnimationFrame(se);const he=Z.getElapsedTime(),Te=i.current,_e=X[Te]||X.idle;P.color.lerp(_e.core,.06),G.color.lerp(_e.core,.06),K.material.color.lerp(_e.ring,.06),B.material.color.lerp(_e.core,.06),U.material.color.lerp(_e.ring,.06);const Qe=Te==="thinking"?2.8:Te==="speaking"?1.7:Te==="listening"?1.4:.8;w.rotation.y+=.004*Qe,w.rotation.x+=.0018*Qe,_.rotation.y-=6e-4,A.rotation.y-=.006*Qe,A.rotation.x-=.0025*Qe,K.rotation.z+=.012*Qe,B.rotation.z-=.014*Qe,U.rotation.z+=.008*Qe,Ve+=(ee-Ve)*.05,oe+=(ie-oe)*.05,l.rotation.y=Ve,l.rotation.x=-oe;const Ue=p.attributes.position,qe=p.attributes.color,q=Ue.array,pe=qe.array,ke=Te==="speaking"?8.5:Te==="listening"?5.5:2,je=Te==="speaking"?.28:Te==="listening"?.2:.08;for(let be=0;be<u;be++){const at=y[be*3],ze=y[be*3+1],D=y[be*3+2],ue=Math.sin(at*2.8+ze*2.2+he*ke)*Math.cos(D*2.2+he*(ke*.85)),de=1+ue*je;q[be*3]=at*de,q[be*3+1]=ze*de,q[be*3+2]=D*de,pe[be*3]=Kc.lerp(pe[be*3],_e.pR+ue*.12,.06),pe[be*3]=Kc.lerp(pe[be*3+1],_e.pG,.06),pe[be*3+2]=Kc.lerp(pe[be*3+2],_e.pB,.06)}Ue.needsUpdate=!0,qe.needsUpdate=!0;const $e=1+Math.sin(he*(ke*1.15))*(je*1.5);j.scale.set($e,$e,$e),f.render(l,h)};return se(),()=>{cancelAnimationFrame(ae),window.removeEventListener("mousemove",Oe),window.removeEventListener("resize",He),f.dispose(),p.dispose(),v.dispose(),E.dispose(),C.dispose(),R.dispose(),P.dispose(),L.dispose(),G.dispose(),K.geometry.dispose(),K.material.dispose(),B.geometry.dispose(),B.material.dispose(),U.geometry.dispose(),U.material.dispose()}},[]);const r=()=>{switch(t){case"listening":return"VOICE ACTIVE • LISTENING...";case"thinking":return"NEURAL PROCESSING • REASONING...";case"speaking":return"SYNTHESIZING • SPEAKING...";default:return"SYSTEM ONLINE • READY"}},s=()=>{switch(t){case"listening":return"border-rose-500/60 shadow-rose-500/30 text-rose-300 glass-panel-glow";case"thinking":return"border-amber-500/60 shadow-amber-500/30 text-amber-300 glass-panel-glow";case"speaking":return"border-emerald-500/60 shadow-emerald-500/30 text-emerald-300 glass-panel-glow";default:return"border-cyan-500/40 shadow-cyan-500/20 text-cyan-300 glass-panel"}};return g.jsxs(g.Fragment,{children:[g.jsx("div",{ref:n,className:"fixed inset-0 w-full h-full pointer-events-none z-0 overflow-hidden"}),g.jsx("div",{className:`fixed inset-0 w-full h-full blur-[150px] opacity-25 pointer-events-none transition-all duration-1000 z-0 ${t==="listening"?"bg-rose-600":t==="thinking"?"bg-amber-600":t==="speaking"?"bg-emerald-600":"bg-cyan-600"}`}),g.jsxs("div",{onClick:e,className:`cursor-pointer z-10 flex items-center gap-3 px-6 py-2.5 rounded-full border text-xs font-mono tracking-wider transition-all duration-500 shadow-2xl hover:scale-105 ${s()}`,children:[g.jsx("span",{className:`w-2.5 h-2.5 rounded-full animate-pulse ${t==="listening"?"bg-rose-400":t==="thinking"?"bg-amber-400":t==="speaking"?"bg-emerald-400":"bg-cyan-400"}`}),g.jsxs("div",{className:"flex items-center gap-0.5 h-4",children:[g.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-1"}`}),g.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-2"}`}),g.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-3"}`}),g.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-2"}`}),g.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-1"}`})]}),g.jsx("span",{className:"font-semibold",children:r()})]})]})};/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Mb=t=>t.replace(/([a-z0-9])([A-Z])/g,"$1-$2").toLowerCase(),tv=(...t)=>t.filter((e,n,i)=>!!e&&e.trim()!==""&&i.indexOf(e)===n).join(" ").trim();/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */var wb={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:2,strokeLinecap:"round",strokeLinejoin:"round"};/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Eb=Q.forwardRef(({color:t="currentColor",size:e=24,strokeWidth:n=2,absoluteStrokeWidth:i,className:r="",children:s,iconNode:a,...o},c)=>Q.createElement("svg",{ref:c,...wb,width:e,height:e,stroke:t,strokeWidth:i?Number(n)*24/Number(e):n,className:tv("lucide",r),...o},[...a.map(([l,h])=>Q.createElement(l,h)),...Array.isArray(s)?s:[s]]));/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Xe=(t,e)=>{const n=Q.forwardRef(({className:i,...r},s)=>Q.createElement(Eb,{ref:s,iconNode:e,className:tv(`lucide-${Mb(t)}`,i),...r}));return n.displayName=`${t}`,n};/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const nv=Xe("Activity",[["path",{d:"M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2",key:"169zse"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Tb=Xe("Bell",[["path",{d:"M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9",key:"1qo2s2"}],["path",{d:"M10.3 21a1.94 1.94 0 0 0 3.4 0",key:"qgo35s"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Yn=Xe("Check",[["path",{d:"M20 6 9 17l-5-5",key:"1gmf2c"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Xs=Xe("ChevronDown",[["path",{d:"m6 9 6 6 6-6",key:"qrunsl"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const bb=Xe("ChevronRight",[["path",{d:"m9 18 6-6-6-6",key:"mthhwq"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const iv=Xe("ChevronUp",[["path",{d:"m18 15-6-6-6 6",key:"153udz"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const rv=Xe("CircleAlert",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["line",{x1:"12",x2:"12",y1:"8",y2:"12",key:"1pkeuh"}],["line",{x1:"12",x2:"12.01",y1:"16",y2:"16",key:"4dfq90"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const sv=Xe("CircleCheck",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"m9 12 2 2 4-4",key:"dzmm74"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ab=Xe("Clock",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["polyline",{points:"12 6 12 12 16 14",key:"68esgv"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Cb=Xe("CloudSun",[["path",{d:"M12 2v2",key:"tus03m"}],["path",{d:"m4.93 4.93 1.41 1.41",key:"149t6j"}],["path",{d:"M20 12h2",key:"1q8mjw"}],["path",{d:"m19.07 4.93-1.41 1.41",key:"1shlcs"}],["path",{d:"M15.947 12.65a4 4 0 0 0-5.925-4.128",key:"dpwdj0"}],["path",{d:"M13 22H7a5 5 0 1 1 4.9-6H13a3 3 0 0 1 0 6Z",key:"s09mg5"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Rb=Xe("Copy",[["rect",{width:"14",height:"14",x:"8",y:"8",rx:"2",ry:"2",key:"17jyea"}],["path",{d:"M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2",key:"zix9uf"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Mh=Xe("Cpu",[["rect",{width:"16",height:"16",x:"4",y:"4",rx:"2",key:"14l7u7"}],["rect",{width:"6",height:"6",x:"9",y:"9",rx:"1",key:"5aljv4"}],["path",{d:"M15 2v2",key:"13l42r"}],["path",{d:"M15 20v2",key:"15mkzm"}],["path",{d:"M2 15h2",key:"1gxd5l"}],["path",{d:"M2 9h2",key:"1bbxkp"}],["path",{d:"M20 15h2",key:"19e6y8"}],["path",{d:"M20 9h2",key:"19tzq7"}],["path",{d:"M9 2v2",key:"165o2o"}],["path",{d:"M9 20v2",key:"i2bqo8"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Nb=Xe("EyeOff",[["path",{d:"M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49",key:"ct8e1f"}],["path",{d:"M14.084 14.158a3 3 0 0 1-4.242-4.242",key:"151rxh"}],["path",{d:"M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143",key:"13bj9a"}],["path",{d:"m2 2 20 20",key:"1ooewy"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const av=Xe("Eye",[["path",{d:"M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0",key:"1nclc0"}],["circle",{cx:"12",cy:"12",r:"3",key:"1v7zrd"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Pb=Xe("FolderDown",[["path",{d:"M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z",key:"1kt360"}],["path",{d:"M12 10v6",key:"1bos4e"}],["path",{d:"m15 13-3 3-3-3",key:"6j2sf0"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ja=Xe("Globe",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20",key:"13o1zl"}],["path",{d:"M2 12h20",key:"9i4pu4"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Lb=Xe("Key",[["path",{d:"m15.5 7.5 2.3 2.3a1 1 0 0 0 1.4 0l2.1-2.1a1 1 0 0 0 0-1.4L19 4",key:"g0fldk"}],["path",{d:"m21 2-9.6 9.6",key:"1j0ho8"}],["circle",{cx:"7.5",cy:"15.5",r:"5.5",key:"yqb3hr"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Jo=Xe("LoaderCircle",[["path",{d:"M21 12a9 9 0 1 1-6.219-8.56",key:"13zald"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Db=Xe("Lock",[["rect",{width:"18",height:"11",x:"3",y:"11",rx:"2",ry:"2",key:"1w4ew1"}],["path",{d:"M7 11V7a5 5 0 0 1 10 0v4",key:"fwvmzm"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ib=Xe("Maximize2",[["polyline",{points:"15 3 21 3 21 9",key:"mznyad"}],["polyline",{points:"9 21 3 21 3 15",key:"1avn1i"}],["line",{x1:"21",x2:"14",y1:"3",y2:"10",key:"ota7mn"}],["line",{x1:"3",x2:"10",y1:"21",y2:"14",key:"1atl0r"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ub=Xe("MessageSquare",[["path",{d:"M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z",key:"1lielz"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ov=Xe("MicOff",[["line",{x1:"2",x2:"22",y1:"2",y2:"22",key:"a6p6uj"}],["path",{d:"M18.89 13.23A7.12 7.12 0 0 0 19 12v-2",key:"80xlxr"}],["path",{d:"M5 10v2a7 7 0 0 0 12 5",key:"p2k8kg"}],["path",{d:"M15 9.34V5a3 3 0 0 0-5.68-1.33",key:"1gzdoj"}],["path",{d:"M9 9v3a3 3 0 0 0 5.12 2.12",key:"r2i35w"}],["line",{x1:"12",x2:"12",y1:"19",y2:"22",key:"x3vr5v"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Yl=Xe("Mic",[["path",{d:"M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z",key:"131961"}],["path",{d:"M19 10v2a7 7 0 0 1-14 0v-2",key:"1vc78b"}],["line",{x1:"12",x2:"12",y1:"19",y2:"22",key:"x3vr5v"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const $m=Xe("Minimize2",[["polyline",{points:"4 14 10 14 10 20",key:"11kfnr"}],["polyline",{points:"20 10 14 10 14 4",key:"rlmsce"}],["line",{x1:"14",x2:"21",y1:"10",y2:"3",key:"o5lafz"}],["line",{x1:"3",x2:"10",y1:"21",y2:"14",key:"1atl0r"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Fb=Xe("MousePointer",[["path",{d:"M12.586 12.586 19 19",key:"ea5xo7"}],["path",{d:"M3.688 3.037a.497.497 0 0 0-.651.651l6.5 15.999a.501.501 0 0 0 .947-.062l1.569-6.083a2 2 0 0 1 1.448-1.479l6.124-1.579a.5.5 0 0 0 .063-.947z",key:"277e5u"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const qm=Xe("Pause",[["rect",{x:"14",y:"4",width:"4",height:"16",rx:"1",key:"zuxfzm"}],["rect",{x:"6",y:"4",width:"4",height:"16",rx:"1",key:"1okwgv"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ym=Xe("Pencil",[["path",{d:"M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z",key:"1a8usu"}],["path",{d:"m15 5 4 4",key:"1mk7zo"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const lv=Xe("Play",[["polygon",{points:"6 3 20 12 6 21 6 3",key:"1oa8hb"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Kl=Xe("Plus",[["path",{d:"M5 12h14",key:"1ays0h"}],["path",{d:"M12 5v14",key:"s699le"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const kb=Xe("RotateCw",[["path",{d:"M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8",key:"1p45f6"}],["path",{d:"M21 3v5h-5",key:"1q7to0"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ob=Xe("Search",[["circle",{cx:"11",cy:"11",r:"8",key:"4ej97u"}],["path",{d:"m21 21-4.3-4.3",key:"1qie3q"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const cv=Xe("Send",[["path",{d:"M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z",key:"1ffxy3"}],["path",{d:"m21.854 2.147-10.94 10.939",key:"12cjpa"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Zi=Xe("Server",[["rect",{width:"20",height:"8",x:"2",y:"2",rx:"2",ry:"2",key:"ngkwjq"}],["rect",{width:"20",height:"8",x:"2",y:"14",rx:"2",ry:"2",key:"iecqi9"}],["line",{x1:"6",x2:"6.01",y1:"6",y2:"6",key:"16zg32"}],["line",{x1:"6",x2:"6.01",y1:"18",y2:"18",key:"nzw8ys"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const $s=Xe("Sparkles",[["path",{d:"M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z",key:"4pj2yx"}],["path",{d:"M20 3v4",key:"1olli1"}],["path",{d:"M22 5h-4",key:"1gvqau"}],["path",{d:"M4 17v2",key:"vumght"}],["path",{d:"M5 18H3",key:"zchphs"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const uv=Xe("Square",[["rect",{width:"18",height:"18",x:"3",y:"3",rx:"2",key:"afitv7"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Bb=Xe("Tag",[["path",{d:"M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z",key:"vktsd0"}],["circle",{cx:"7.5",cy:"7.5",r:".5",fill:"currentColor",key:"kqv944"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const zb=Xe("Target",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["circle",{cx:"12",cy:"12",r:"6",key:"1vlfrh"}],["circle",{cx:"12",cy:"12",r:"2",key:"1c9p78"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Km=Xe("Terminal",[["polyline",{points:"4 17 10 11 4 5",key:"akl6gq"}],["line",{x1:"12",x2:"20",y1:"19",y2:"19",key:"q2wloq"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const uf=Xe("Timer",[["line",{x1:"10",x2:"14",y1:"2",y2:"2",key:"14vaq8"}],["line",{x1:"12",x2:"15",y1:"14",y2:"11",key:"17fdiu"}],["circle",{cx:"12",cy:"14",r:"8",key:"1e1u0o"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Vb=Xe("Trash2",[["path",{d:"M3 6h18",key:"d0wm0j"}],["path",{d:"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6",key:"4alrt4"}],["path",{d:"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2",key:"v07s0e"}],["line",{x1:"10",x2:"10",y1:"11",y2:"17",key:"1uufr5"}],["line",{x1:"14",x2:"14",y1:"11",y2:"17",key:"xtxkd"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Gb=Xe("TriangleAlert",[["path",{d:"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3",key:"wmoenq"}],["path",{d:"M12 9v4",key:"juzpu7"}],["path",{d:"M12 17h.01",key:"p32p05"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Hb=Xe("Undo2",[["path",{d:"M9 14 4 9l5-5",key:"102s5s"}],["path",{d:"M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5a5.5 5.5 0 0 1-5.5 5.5H11",key:"f3b9sd"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const dv=Xe("Volume2",[["path",{d:"M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z",key:"uqj9uw"}],["path",{d:"M16 9a5 5 0 0 1 0 6",key:"1q6k2b"}],["path",{d:"M19.364 18.364a9 9 0 0 0 0-12.728",key:"ijwkga"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Wb=Xe("Wrench",[["path",{d:"M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z",key:"cbrjhi"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const jr=Xe("X",[["path",{d:"M18 6 6 18",key:"1bl5f8"}],["path",{d:"m6 6 12 12",key:"d8bk6v"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Zm=Xe("Zap",[["path",{d:"M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z",key:"1xq2db"}]]),jb={idle:"from-cyan-400/80 to-blue-500/80 shadow-[0_0_16px_rgba(34,211,238,0.45)]",listening:"from-rose-400 to-cyan-400 shadow-[0_0_20px_rgba(244,63,94,0.65)]",thinking:"from-amber-400 to-cyan-400 shadow-[0_0_18px_rgba(245,158,11,0.6)] animate-spin",speaking:"from-emerald-400 to-cyan-400 shadow-[0_0_20px_rgba(16,185,129,0.65)]"},Xb={idle:"FRIDAY",listening:"Listening...",thinking:"Thinking...",speaking:"Speaking..."},$b=({state:t,isVoiceActive:e,audioLevel:n,transcript:i,isPopupOpen:r,onToggleMic:s,onPttHold:a,onPttRelease:o,onStop:c,onTogglePopup:l,onOpenHud:h})=>{const f=Math.min(1,Math.max(0,n*12)),u=i||(e&&t==="idle"?'Listening ("Friday")':Xb[t]),p=[.55,.85,1,.85,.55],m=Q.useRef(!1),y=d=>{if(d.button!==0||d.target.closest('[data-no-drag="true"]'))return;m.current=!1;let w=d.screenX,M=d.screenY;const E=C=>{var P,A;const _=C.screenX-w,R=C.screenY-M;(Math.abs(_)>=2||Math.abs(R)>=2)&&(m.current=!0,w=C.screenX,M=C.screenY,(A=(P=window.electronAPI)==null?void 0:P.moveWindowBy)==null||A.call(P,_,R))},T=()=>{window.removeEventListener("pointermove",E),window.removeEventListener("pointerup",T),setTimeout(()=>{m.current=!1},50)};window.addEventListener("pointermove",E),window.addEventListener("pointerup",T)},x=()=>{m.current||l()};return g.jsxs("div",{onPointerDown:y,className:"friday-glass-capsule flex items-center justify-between gap-2.5 w-[352px] h-[64px] px-3 rounded-full border border-cyan-400/30 select-none cursor-grab active:cursor-grabbing",children:[g.jsxs("button",{type:"button",onClick:x,title:r?"Drag to move · Click to collapse":"Drag to move · Click to expand",className:"relative flex items-center justify-center w-10 h-10 rounded-full shrink-0 group focus:outline-none",children:[g.jsx("span",{className:`absolute inset-0 rounded-full bg-gradient-to-tr opacity-85 transition-transform duration-150 ${jb[t]}`,style:{transform:`scale(${t==="listening"?1+f*.22:t==="speaking"?1.08:1})`}}),g.jsx("span",{className:"relative z-10 flex items-center justify-center gap-[2.5px] w-8 h-8 rounded-full bg-slate-950/90 border border-white/10",children:p.map((d,v)=>{const w=t==="listening"?Math.max(4,Math.round(4+f*14*d)):t==="speaking"?Math.round(6+10*d):t==="thinking"?8:Math.round(4+3*d);return g.jsx("span",{className:`w-[2.5px] rounded-full transition-all duration-100 ${t==="listening"?"bg-rose-400":t==="speaking"?"bg-emerald-400 audio-bar":t==="thinking"?"bg-amber-400 animate-pulse":"bg-cyan-400/80"}`,style:t==="speaking"?void 0:{height:`${w}px`}},v)})})]}),g.jsxs("button",{type:"button",onClick:x,className:"flex-1 min-w-0 text-left px-1 focus:outline-none",title:"Drag to move · Click to toggle FRIDAY popup",children:[g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsx("span",{className:`w-1.5 h-1.5 rounded-full shrink-0 ${t==="listening"?"bg-rose-400 animate-ping":t==="speaking"?"bg-emerald-400 animate-pulse":t==="thinking"?"bg-amber-400 animate-pulse":"bg-cyan-400"}`}),g.jsx("span",{className:"text-xs font-mono font-medium text-slate-100 truncate",children:u})]}),g.jsx("div",{className:"text-[10px] font-mono text-slate-400 truncate",children:r?"Ctrl+Shift+F to collapse":"Ctrl+Shift+Space voice · Drag to move"})]}),g.jsxs("div",{"data-no-drag":"true",className:"flex items-center gap-1.5 shrink-0",children:[(t==="speaking"||t==="thinking")&&g.jsx("button",{type:"button",onClick:c,title:"Stop",className:"p-2 rounded-full bg-rose-500/20 border border-rose-500/50 text-rose-300 hover:bg-rose-500/30 transition-colors",children:g.jsx(uv,{className:"w-3.5 h-3.5 fill-current"})}),g.jsx("button",{type:"button",onClick:s,onMouseDown:a,onMouseUp:o,onTouchStart:a,onTouchEnd:o,title:e?"Mute Voice (or hold to Push-to-Talk)":"Activate Voice (or hold to Push-to-Talk)",className:`p-2 rounded-full border transition-all ${e?"bg-rose-500/25 border-rose-400 text-rose-300 shadow-[0_0_12px_rgba(244,63,94,0.4)]":"bg-slate-900/90 border-slate-700 text-slate-300 hover:text-white hover:border-cyan-500/50"}`,children:e?g.jsx(Yl,{className:"w-3.5 h-3.5"}):g.jsx(ov,{className:"w-3.5 h-3.5"})}),r&&h&&g.jsx("button",{type:"button",onClick:h,title:"Expand to Full HUD",className:"p-2 rounded-full bg-slate-900/90 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors",children:g.jsx(Ib,{className:"w-3.5 h-3.5"})}),g.jsx("button",{type:"button",onClick:l,title:r?"Collapse to Capsule":"Open Popup",className:"p-2 rounded-full bg-slate-900/90 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors",children:r?g.jsx(Xs,{className:"w-3.5 h-3.5"}):g.jsx(iv,{className:"w-3.5 h-3.5"})})]})]})},mr=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t};let Ts=null,pa=null;async function ki(t=!1){return!t&&Ts?Ts:pa||(pa=fetch(`${mr()}/api/session/token`).then(e=>e.ok?e.json():null).then(e=>(Ts=(e==null?void 0:e.token)||null,Ts)).catch(()=>null).finally(()=>{pa=null}),pa)}async function Qn(t,e){let n=await ki();const i={"Content-Type":"application/json"};n&&(i["X-Friday-Token"]=n);let r=await fetch(`${mr()}${t}`,{method:"POST",headers:i,body:JSON.stringify(e)});return(r.status===401||r.status===403)&&(Ts=null,n=await ki(!0),n&&(i["X-Friday-Token"]=n),r=await fetch(`${mr()}${t}`,{method:"POST",headers:i,body:JSON.stringify(e)})),r}async function vl(t){let e=await ki();const n={};e&&(n["X-Friday-Token"]=e);let i=await fetch(`${mr()}${t}`,{method:"DELETE",headers:n});return(i.status===401||i.status===403)&&(Ts=null,e=await ki(!0),e&&(n["X-Friday-Token"]=e),i=await fetch(`${mr()}${t}`,{method:"DELETE",headers:n})),i}async function qb(t=!1){const e=mr().replace(/^http/,"ws"),n=await ki(t);return n?`${e}/ws?token=${encodeURIComponent(n)}`:`${e}/ws`}function df(t=!1){const e=mr();ki().then(n=>{const i={"Content-Type":"application/json"};n&&(i["X-Friday-Token"]=n),fetch(`${e}/api/tts/stop${t?"?cancel_task=true":""}`,{method:"POST",headers:i}).catch(()=>{})})}const Yb=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},Kb=({isOpen:t,onClose:e,onProviderSaved:n,onActivateProvider:i,currentProvider:r})=>{const[s,a]=Q.useState(null),[o,c]=Q.useState(""),[l,h]=Q.useState(""),[f,u]=Q.useState(""),[p,m]=Q.useState(""),[y,x]=Q.useState([]),[d,v]=Q.useState(""),[w,M]=Q.useState(!1),[E,T]=Q.useState(!1),[C,_]=Q.useState(null),[R,P]=Q.useState(!1),[A,L]=Q.useState([]),[G,j]=Q.useState(!1),[k,K]=Q.useState(null),[B,U]=Q.useState(null),[X,ee]=Q.useState(null),[ie,oe]=Q.useState({}),Ve=Q.useRef(null),Oe=q=>{ee(q),setTimeout(()=>ee(null),3500)},He=async()=>{j(!0);try{const pe=await(await fetch(`${Yb()}/api/custom-providers`)).json();pe.success&&pe.providers&&L(pe.providers)}catch(q){console.error("Failed to load custom providers:",q)}finally{j(!1)}};if(Q.useEffect(()=>{t&&(He(),_(null))},[t]),!t||typeof document>"u")return null;const Z=()=>{a(null),c(""),h(""),u(""),m(""),x([]),v(""),_(null)},ae=q=>{a(q),c(q.name),h(q.base_url),m(q.model_name);const pe=q.models&&q.models.length>0?[...q.models]:[q.model_name];x(pe),u(""),_(null),Ve.current&&Ve.current.scrollIntoView({behavior:"smooth",block:"start"})},se=async()=>{if(!l.trim()){_({success:!1,error:"Please enter a Base URL."});return}T(!0),_(null);try{const pe=await(await Qn("/api/custom-providers/test",{base_url:l.trim(),api_key:f.trim()||void 0,model_name:p.trim()||void 0})).json();if(_(pe),pe.success&&pe.models_found&&pe.models_found.length>0){const ke=pe.models_found,je=Array.from(new Set([...y,...ke]));x(je),p.trim()||m(ke[0])}}catch(q){_({success:!1,error:`Network error: ${q.message||q}`})}finally{T(!1)}},he=()=>{const q=d.trim();q&&(y.includes(q)||(x([...y,q]),p.trim()||m(q)),v(""))},Te=q=>{const pe=y.filter(ke=>ke!==q);x(pe),p===q&&m(pe.length>0?pe[0]:"")},_e=async(q=!1)=>{if(!o.trim()){alert('Please provide a provider name (e.g. "LM Studio" or "Together AI").');return}if(!l.trim()){alert('Please provide an endpoint Base URL (e.g. "http://localhost:1234/v1").');return}const pe=p.trim()||(y.length>0?y[0]:"");if(!pe){alert("Please provide or select at least one Model ID/Name.");return}P(!0);try{const ke={name:o.trim(),base_url:l.trim(),model_name:pe,models:y.length>0?y:[pe]};s?(ke.id=s.id,ke.api_key=f.trim()?f.trim():"__KEEP_EXISTING__"):ke.api_key=f.trim()||void 0;const $e=await(await Qn("/api/custom-providers",ke)).json();$e.success?(Oe(s?`Successfully updated "${o.trim()}"!`:`Successfully added "${o.trim()}"!`),await He(),n&&n(),q&&i?(i(pe,`custom:${$e.provider.id}`),e()):Z()):alert($e.error||"Failed to save provider.")}catch(ke){alert(`Save error: ${ke.message||ke}`)}finally{P(!1)}},Qe=async(q,pe)=>{var ke;U(q);try{const $e=await(await Qn(`/api/custom-providers/${q}/refresh-models`,{})).json();$e.success?(Oe(`Refreshed ${((ke=$e.models_found)==null?void 0:ke.length)||0} models for ${pe}!`),await He(),n&&n(),s&&s.id===q&&x($e.models_found||[])):alert($e.error||"Failed to refresh models.")}catch(je){alert(`Refresh error: ${je.message||je}`)}finally{U(null)}},Ue=async(q,pe)=>{if(confirm(`Delete custom provider "${pe}"?`)){K(q);try{const je=await(await vl(`/api/custom-providers/${q}`)).json();je.success?(Oe(`Deleted "${pe}".`),s&&s.id===q&&Z(),await He(),n&&n()):alert(je.error||"Failed to delete provider.")}catch(ke){alert(`Delete error: ${ke.message||ke}`)}finally{K(null)}}},qe=g.jsx("div",{className:"fixed inset-0 z-[99999] flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200 font-mono",style:{zIndex:99999},onClick:e,children:g.jsxs("div",{className:"relative w-full max-w-3xl max-h-[92vh] flex flex-col rounded-3xl bg-slate-950/95 border border-emerald-500/40 shadow-2xl shadow-emerald-950/50 text-slate-100 overflow-hidden",style:{zIndex:1e5},onClick:q=>q.stopPropagation(),children:[X&&g.jsxs("div",{className:"absolute top-3 left-1/2 -translate-x-1/2 z-50 px-4 py-1.5 rounded-full bg-emerald-500 text-slate-950 font-bold text-xs shadow-xl flex items-center gap-1.5 animate-in fade-in slide-in-from-top-2",children:[g.jsx(sv,{className:"w-3.5 h-3.5"}),g.jsx("span",{children:X})]}),g.jsxs("div",{className:"flex items-center justify-between px-6 py-4 border-b border-emerald-500/20 bg-slate-900/60 flex-shrink-0",children:[g.jsxs("div",{className:"flex items-center gap-3",children:[g.jsx("div",{className:"p-2 rounded-xl bg-emerald-950/80 border border-emerald-500/40 text-emerald-400 shadow-md shadow-emerald-950/40",children:g.jsx(Zi,{className:"w-5 h-5"})}),g.jsxs("div",{children:[g.jsxs("h2",{className:"text-sm font-bold text-white tracking-wide uppercase flex items-center gap-2",children:[g.jsx("span",{children:"Custom OpenAI Endpoints"}),g.jsx("span",{className:"text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30",children:"OPENAI-COMPATIBLE"})]}),g.jsx("p",{className:"text-[11px] text-slate-400 font-sans",children:"Connect LM Studio, vLLM, Ollama, Together AI, DeepSeek, or any OpenAI-compatible server."})]})]}),g.jsx("button",{onClick:e,className:"p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors",children:g.jsx(jr,{className:"w-5 h-5"})})]}),g.jsxs("div",{className:"flex-1 overflow-y-auto p-6 space-y-6",children:[g.jsxs("div",{ref:Ve,className:`p-4 rounded-2xl transition-all duration-200 border ${s?"bg-emerald-950/20 border-emerald-500/60 shadow-lg shadow-emerald-950/30":"bg-slate-900/50 border-slate-800"} space-y-4`,children:[g.jsxs("div",{className:"flex items-center justify-between",children:[g.jsx("div",{className:"text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-2",children:s?g.jsxs(g.Fragment,{children:[g.jsx(Ym,{className:"w-3.5 h-3.5 text-emerald-400"}),g.jsxs("span",{children:["Edit Endpoint: ",g.jsx("strong",{className:"text-white",children:s.name})]})]}):g.jsxs(g.Fragment,{children:[g.jsx($s,{className:"w-3.5 h-3.5 text-emerald-400"}),g.jsx("span",{children:"Configure New Endpoint"})]})}),s&&g.jsxs("button",{type:"button",onClick:Z,className:"px-2 py-0.5 rounded-lg text-[10px] text-slate-400 hover:text-white hover:bg-slate-800 flex items-center gap-1 border border-slate-700 transition-colors",children:[g.jsx(Hb,{className:"w-3 h-3"}),g.jsx("span",{children:"Cancel Edit"})]})]}),g.jsxs("div",{className:"grid grid-cols-1 md:grid-cols-2 gap-3.5",children:[g.jsxs("div",{children:[g.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider mb-1",children:"Provider Name *"}),g.jsxs("div",{className:"relative",children:[g.jsx("input",{type:"text",placeholder:"e.g. LM Studio, Together AI, vLLM",value:o,onChange:q=>c(q.target.value),className:"w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),g.jsx(Zi,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"})]})]}),g.jsxs("div",{children:[g.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider mb-1",children:"Primary / Default Model ID *"}),g.jsxs("div",{className:"relative",children:[g.jsx("input",{type:"text",placeholder:"e.g. local-model, llama-3.3-70b",value:p,onChange:q=>{m(q.target.value),q.target.value.trim()&&!y.includes(q.target.value.trim())&&x([q.target.value.trim(),...y])},className:"w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),g.jsx(Mh,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"})]})]}),g.jsxs("div",{className:"md:col-span-2",children:[g.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider mb-1",children:"Base URL (OpenAI-compatible) *"}),g.jsxs("div",{className:"relative",children:[g.jsx("input",{type:"text",placeholder:"e.g. http://localhost:1234/v1 or https://api.together.xyz/v1",value:l,onChange:q=>h(q.target.value),className:"w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),g.jsx(Ja,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"})]})]}),g.jsxs("div",{className:"md:col-span-2",children:[g.jsxs("div",{className:"flex items-center justify-between mb-1",children:[g.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider",children:"API Key (Optional for local servers)"}),s&&s.has_api_key&&g.jsxs("span",{className:"text-[10px] text-emerald-400 flex items-center gap-1",children:[g.jsx(Yn,{className:"w-3 h-3"}),g.jsxs("span",{children:["Existing API key stored: ",s.masked_key||"Configured"]})]})]}),g.jsxs("div",{className:"relative",children:[g.jsx("input",{type:w?"text":"password",placeholder:s&&s.has_api_key?"Leave blank to keep existing key, or type new key to replace":"sk-...",value:f,onChange:q=>u(q.target.value),className:"w-full pl-8 pr-10 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),g.jsx(Lb,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"}),g.jsx("button",{type:"button",onClick:()=>M(!w),className:"absolute right-2.5 top-2 text-slate-500 hover:text-slate-300",children:w?g.jsx(Nb,{className:"w-4 h-4"}):g.jsx(av,{className:"w-4 h-4"})})]})]})]}),C&&g.jsxs("div",{className:`p-3 rounded-xl text-xs flex flex-col gap-1 border ${C.success?"bg-emerald-950/40 border-emerald-500/40 text-emerald-300":"bg-rose-950/40 border-rose-500/40 text-rose-300"}`,children:[g.jsxs("div",{className:"flex items-center gap-2 font-semibold",children:[C.success?g.jsx(Yn,{className:"w-4 h-4 text-emerald-400"}):g.jsx(rv,{className:"w-4 h-4 text-rose-400"}),g.jsx("span",{children:C.message||C.error})]}),C.models_found&&C.models_found.length>0&&g.jsxs("div",{className:"mt-1 pt-1.5 border-t border-emerald-500/20 text-[10px]",children:[g.jsxs("div",{className:"flex items-center justify-between mb-1",children:[g.jsxs("span",{className:"text-slate-400 font-medium",children:["Discovered ",C.models_found.length," model(s) on endpoint:"]}),g.jsx("button",{type:"button",onClick:()=>{const q=Array.from(new Set([...y,...C.models_found]));x(q)},className:"text-emerald-400 hover:text-emerald-300 underline font-semibold",children:"Add all to models list"})]}),g.jsx("div",{className:"flex flex-wrap gap-1 max-h-24 overflow-y-auto custom-scrollbar pt-1",children:C.models_found.map(q=>g.jsxs("button",{type:"button",onClick:()=>{m(q),y.includes(q)||x([...y,q])},className:`px-1.5 py-0.5 rounded text-[10px] border transition-colors flex items-center gap-1 ${p===q?"bg-emerald-500 text-slate-950 border-emerald-400 font-bold":"bg-emerald-900/60 hover:bg-emerald-800 text-emerald-200 border-emerald-500/30"}`,children:[g.jsx("span",{children:q}),p===q&&g.jsx(Yn,{className:"w-2.5 h-2.5"})]},q))})]})]}),g.jsxs("div",{className:"p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-2",children:[g.jsxs("div",{className:"flex items-center justify-between text-[11px]",children:[g.jsxs("span",{className:"font-bold text-slate-300 uppercase tracking-wider flex items-center gap-1.5",children:[g.jsx(Bb,{className:"w-3 h-3 text-cyan-400"}),g.jsxs("span",{children:["Models in Neural Engine Dropdown (",y.length,")"]})]}),g.jsx("span",{className:"text-[10px] text-slate-500",children:"Click model to set as default"})]}),g.jsxs("div",{className:"flex flex-wrap gap-1.5 min-h-8 p-1.5 rounded-lg bg-slate-900/80 border border-slate-800",children:[y.length===0&&g.jsx("span",{className:"text-[10px] text-slate-500 italic p-1",children:'No models added yet. Run "Test Connection" or type model IDs below.'}),y.map(q=>{const pe=p===q;return g.jsxs("div",{className:`group flex items-center gap-1.5 pl-2 pr-1 py-0.5 rounded-lg text-[10px] border transition-all ${pe?"bg-emerald-950/90 border-emerald-500 text-emerald-200 font-semibold shadow-sm shadow-emerald-950":"bg-slate-800/80 border-slate-700 text-slate-300 hover:border-slate-500"}`,children:[g.jsxs("button",{type:"button",onClick:()=>m(q),title:"Click to set as primary/default model",className:"flex items-center gap-1 text-left",children:[g.jsx("span",{children:q}),pe&&g.jsx("span",{className:"text-[8px] px-1 rounded bg-emerald-500 text-slate-950 font-bold uppercase tracking-wider",children:"DEFAULT"})]}),g.jsx("button",{type:"button",onClick:ke=>{ke.stopPropagation(),Te(q)},className:"p-0.5 rounded text-slate-400 hover:text-rose-400 hover:bg-rose-950/40 transition-colors",title:"Remove model from dropdown",children:g.jsx(jr,{className:"w-3 h-3"})})]},q)})]}),g.jsxs("div",{className:"flex items-center gap-2 pt-1",children:[g.jsx("input",{type:"text",value:d,onChange:q=>v(q.target.value),onKeyDown:q=>{q.key==="Enter"&&(q.preventDefault(),he())},placeholder:"Add custom model ID (e.g. mistral-nemo, llama-3.1-8b)",className:"flex-1 bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1 text-[11px] text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyan-500"}),g.jsxs("button",{type:"button",onClick:he,disabled:!d.trim(),className:"px-2.5 py-1 rounded-lg border border-cyan-500/40 bg-cyan-950/60 hover:bg-cyan-900 text-cyan-300 text-[10px] font-semibold flex items-center gap-1 transition-all disabled:opacity-40",children:[g.jsx(Kl,{className:"w-3 h-3"}),g.jsx("span",{children:"Add Model"})]})]})]}),g.jsxs("div",{className:"flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800",children:[g.jsxs("button",{type:"button",onClick:se,disabled:E||!l.trim(),className:"px-3.5 py-1.5 rounded-xl border border-cyan-500/40 bg-cyan-950/40 hover:bg-cyan-900/60 text-cyan-300 text-xs flex items-center gap-1.5 transition-all disabled:opacity-50",children:[E?g.jsx(Jo,{className:"w-3.5 h-3.5 animate-spin"}):g.jsx(Ja,{className:"w-3.5 h-3.5"}),g.jsx("span",{children:E?"Pinging Endpoint...":"Test Connection"})]}),g.jsxs("div",{className:"flex items-center gap-2",children:[g.jsx("button",{type:"button",onClick:()=>_e(!1),disabled:R||!o.trim()||!l.trim()||!p.trim()&&y.length===0,className:"px-3.5 py-1.5 rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs transition-all disabled:opacity-50",children:R?g.jsx(Jo,{className:"w-3.5 h-3.5 animate-spin"}):s?"Update Endpoint":"Save Endpoint"}),g.jsxs("button",{type:"button",onClick:()=>_e(!0),disabled:R||!o.trim()||!l.trim()||!p.trim()&&y.length===0,className:"px-4 py-1.5 rounded-xl border border-emerald-500/60 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs flex items-center gap-1.5 shadow-lg shadow-emerald-950/60 transition-all disabled:opacity-50",children:[g.jsx(lv,{className:"w-3.5 h-3.5 fill-current"}),g.jsx("span",{children:s?"Update & Activate":"Save & Activate"})]})]})]})]}),g.jsxs("div",{className:"space-y-3",children:[g.jsxs("div",{className:"text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center justify-between",children:[g.jsxs("span",{children:["Configured Endpoints (",A.length,")"]}),G&&g.jsx(Jo,{className:"w-3 h-3 animate-spin text-emerald-400"})]}),A.length===0&&!G&&g.jsx("div",{className:"text-center py-8 text-slate-500 text-xs rounded-2xl border border-dashed border-slate-800",children:"No custom endpoints configured yet. Configure one above to expose its models in the Neural Engine menu."}),g.jsx("div",{className:"space-y-2.5",children:A.map(q=>{const pe=r===`custom:${q.id}`||r===q.id,ke=(s==null?void 0:s.id)===q.id,je=q.models&&q.models.length>0?q.models:[q.model_name];return g.jsx("div",{className:`p-3.5 rounded-2xl border transition-all ${ke?"bg-emerald-950/40 border-emerald-500 text-emerald-100 shadow-md shadow-emerald-950/40 ring-1 ring-emerald-500/50":pe?"bg-emerald-950/30 border-emerald-500/50 text-emerald-200":"bg-slate-900/40 border-slate-800/80 text-slate-300 hover:border-slate-700"}`,children:g.jsxs("div",{className:"flex items-start justify-between gap-3",children:[g.jsxs("div",{className:"flex-1 min-w-0",children:[g.jsxs("div",{className:"flex flex-wrap items-center gap-2",children:[g.jsx("span",{className:"font-bold text-xs text-white",children:q.name}),g.jsxs("span",{className:"text-[9px] px-1.5 py-0.2 rounded bg-slate-800 text-slate-300 border border-slate-700",children:[je.length," model",je.length===1?"":"s"]}),pe&&g.jsx("span",{className:"text-[9px] px-1.5 py-0.2 rounded bg-emerald-500 text-slate-950 font-bold",children:"ACTIVE"}),ke&&g.jsx("span",{className:"text-[9px] px-1.5 py-0.2 rounded bg-cyan-500/20 text-cyan-300 border border-cyan-500/40",children:"CURRENTLY EDITING"})]}),g.jsxs("div",{className:"text-[10px] text-slate-500 truncate mt-0.5",children:[q.base_url," • ",q.has_api_key?"API Key secured":"No Auth"]}),g.jsx("div",{className:"mt-2",children:g.jsxs("div",{className:"flex flex-wrap gap-1 items-center",children:[(ie[q.id]||je.length<=4?je:je.slice(0,3)).map($e=>g.jsxs("span",{className:`text-[9px] px-1.5 py-0.5 rounded border font-mono ${$e===q.model_name?"bg-emerald-900/70 text-emerald-200 border-emerald-500/40 font-semibold":"bg-slate-950 text-slate-400 border-slate-800"}`,children:[$e,$e===q.model_name&&" (default)"]},$e)),je.length>4&&g.jsx("button",{type:"button",onClick:()=>oe($e=>({...$e,[q.id]:!$e[q.id]})),className:"text-[9px] px-2 py-0.5 rounded bg-slate-800/80 hover:bg-slate-700 text-emerald-300 border border-slate-700 hover:border-emerald-500/40 transition-colors font-mono flex items-center gap-1",children:ie[q.id]?g.jsxs(g.Fragment,{children:[g.jsx(Xs,{className:"w-2.5 h-2.5 rotate-180"}),g.jsx("span",{children:"collapse"})]}):g.jsxs(g.Fragment,{children:[g.jsx(Xs,{className:"w-2.5 h-2.5"}),g.jsxs("span",{children:["+",je.length-3," more"]})]})})]})})]}),g.jsxs("div",{className:"flex items-center gap-1.5 flex-shrink-0",children:[g.jsx("button",{type:"button",onClick:()=>Qe(q.id,q.name),disabled:B===q.id,className:"p-1.5 rounded-lg text-slate-400 hover:text-cyan-300 hover:bg-cyan-950/40 transition-colors border border-transparent hover:border-cyan-500/30",title:"Refresh models from endpoint",children:g.jsx(kb,{className:`w-3.5 h-3.5 ${B===q.id?"animate-spin text-cyan-400":""}`})}),g.jsx("button",{type:"button",onClick:()=>ae(q),className:"p-1.5 rounded-lg text-slate-400 hover:text-emerald-300 hover:bg-emerald-950/40 transition-colors border border-transparent hover:border-emerald-500/30",title:"Edit endpoint parameters, models, or API key",children:g.jsx(Ym,{className:"w-3.5 h-3.5"})}),!pe&&i&&g.jsx("button",{type:"button",onClick:()=>{i(q.model_name,`custom:${q.id}`),e()},className:"px-2.5 py-1 rounded-lg bg-emerald-950 border border-emerald-500/40 text-emerald-300 hover:bg-emerald-900 text-[10px] font-semibold transition-colors",children:"Activate"}),g.jsx("button",{type:"button",onClick:()=>Ue(q.id,q.name),disabled:k===q.id,className:"p-1.5 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-950/40 transition-colors border border-transparent hover:border-rose-500/30",title:"Delete endpoint",children:k===q.id?g.jsx(Jo,{className:"w-3.5 h-3.5 animate-spin"}):g.jsx(Vb,{className:"w-3.5 h-3.5"})})]})]})},q.id)})})]})]}),g.jsxs("div",{className:"px-6 py-3 border-t border-slate-800 bg-slate-900/40 flex items-center justify-between text-[11px] text-slate-400 font-sans flex-shrink-0",children:[g.jsx("span",{children:"All saved models automatically populate in the Neural Engine menu."}),g.jsx("button",{type:"button",onClick:e,className:"px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-mono transition-colors",children:"Close"})]})]})});return xx.createPortal(qe,document.body)},ff=({currentModel:t,availableModels:e,onSelectModel:n,onRefreshModels:i,compact:r=!1})=>{const[s,a]=Q.useState(!1),[o,c]=Q.useState(!1),[l,h]=Q.useState(""),[f,u]=Q.useState("all"),p=Q.useRef(null);Q.useEffect(()=>{const A=L=>{p.current&&!p.current.contains(L.target)&&a(!1)};return document.addEventListener("mousedown",A),()=>document.removeEventListener("mousedown",A)},[]);const m=e.find(A=>A.id&&A.id===t||A.name===t)||{name:t,provider:t.includes("/")&&!t.startsWith("openai/")?"openrouter":"ollama"},y=A=>{n(A.id||A.name,A.provider),a(!1)},x=e.filter(A=>{const L=A.name.toLowerCase().includes(l.toLowerCase())||A.description&&A.description.toLowerCase().includes(l.toLowerCase())||A.provider.toLowerCase().includes(l.toLowerCase()),G=f==="all"||(f==="custom"?A.provider.toLowerCase().startsWith("custom"):A.provider.toLowerCase()===f);return L&&G}),d=x.filter(A=>A.provider.toLowerCase().startsWith("custom")),v=x.filter(A=>A.provider.toLowerCase()==="openrouter"),w=x.filter(A=>A.provider.toLowerCase()==="ollama"),M=x.filter(A=>A.provider.toLowerCase()==="groq"),E=Q.useMemo(()=>{const A={};for(const L of d){const G=L.custom_id||L.provider;if(!A[G]){let j=L.provider_name;if(!j){const k=L.name.match(/^(.+?)\s*\(/);j=k?k[1]:"Custom Endpoint"}A[G]={id:G,name:j,baseUrl:L.base_url,models:[]}}A[G].models.push(L)}return Object.values(A)},[d]),[T,C]=Q.useState({}),_=A=>{if(l.trim().length>0)return!0;if(T[A]!==void 0)return T[A];const L=E.find(j=>j.id===A);return!L||L.models.some(j=>j.id&&j.id===t||j.name===t)?!0:E.length<=1},R=(A,L)=>{L.stopPropagation(),C(G=>{const j=_(A);return{...G,[A]:!j}})},P=A=>{const L=A.toLowerCase();if(L.startsWith("custom"))return"bg-emerald-950/80 border-emerald-500/40 text-emerald-300";switch(L){case"openrouter":return"bg-purple-950/80 border-purple-500/40 text-purple-300";case"groq":return"bg-amber-950/80 border-amber-500/40 text-amber-300";case"ollama":default:return"bg-cyan-950/80 border-cyan-500/40 text-cyan-300"}};return g.jsxs("div",{className:"relative font-mono select-none",ref:p,children:[g.jsxs("button",{type:"button",onClick:()=>a(!s),className:"flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-cyan-500/40 text-[11px] shadow-xl backdrop-blur-lg hover:border-cyan-400 hover:bg-slate-900/60 transition-all group",children:[g.jsx(Mh,{className:"w-3.5 h-3.5 text-cyan-400 group-hover:scale-110 transition-transform"}),g.jsx("span",{className:"font-semibold text-slate-100 max-w-[130px] truncate",children:m.name}),g.jsx("span",{className:`text-[9px] px-1.5 py-0.5 rounded border uppercase tracking-wider font-bold ${P(m.provider)}`,children:m.provider}),g.jsx(Xs,{className:`w-3 h-3 text-slate-400 transition-transform duration-200 ${s?"rotate-180 text-cyan-400":""}`})]}),s&&g.jsxs("div",{className:"absolute right-0 mt-2 w-80 sm:w-96 rounded-2xl bg-slate-950/95 border border-cyan-500/30 shadow-2xl backdrop-blur-2xl p-2.5 z-50 animate-in fade-in zoom-in-95 duration-150 text-xs",children:[g.jsxs("div",{className:"px-2 py-1 text-[10px] font-bold tracking-widest text-slate-400 uppercase border-b border-slate-800/80 mb-2 flex items-center justify-between",children:[g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsx($s,{className:"w-3 h-3 text-cyan-400"}),g.jsx("span",{children:"Select Neural Engine"})]}),g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsxs("button",{type:"button",onClick:A=>{A.stopPropagation(),c(!0),a(!1)},className:"px-2 py-0.5 rounded-lg border border-emerald-500/40 bg-emerald-950/70 hover:bg-emerald-900/90 text-emerald-300 text-[9px] font-bold flex items-center gap-1 transition-all shadow-sm hover:border-emerald-400",title:"Configure custom OpenAI-compatible endpoints",children:[g.jsx(Kl,{className:"w-2.5 h-2.5 text-emerald-400"}),g.jsx("span",{children:"+ CUSTOM"})]}),g.jsx("span",{className:"text-[9px] text-cyan-400/70 font-mono",children:e.length})]})]}),g.jsxs("div",{className:"relative mb-2",children:[g.jsx(Ob,{className:"w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-500"}),g.jsx("input",{type:"text",value:l,onChange:A=>h(A.target.value),placeholder:"Search by name, provider...",className:"w-full bg-slate-900/90 border border-slate-800 rounded-xl pl-8 pr-2.5 py-1 text-[11px] text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50"})]}),g.jsxs("button",{type:"button",onClick:A=>{A.stopPropagation(),c(!0),a(!1)},className:"w-full mb-2 py-1.5 px-3 rounded-xl border border-emerald-500/40 bg-emerald-950/40 hover:bg-emerald-900/60 text-emerald-300 text-[11px] font-bold flex items-center justify-between transition-all shadow-md shadow-emerald-950/30 group",children:[g.jsxs("span",{className:"flex items-center gap-1.5",children:[g.jsx(Zi,{className:"w-3.5 h-3.5 text-emerald-400"}),g.jsx("span",{children:"Configure Custom Endpoints"})]}),g.jsxs("span",{className:"flex items-center gap-1 text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-200 border border-emerald-500/30 group-hover:bg-emerald-500/40",children:[g.jsx(Kl,{className:"w-2.5 h-2.5"}),g.jsx("span",{children:"Add / Manage"})]})]}),g.jsxs("div",{className:"flex items-center gap-1 mb-2 px-1 overflow-x-auto",children:[g.jsx("button",{onClick:()=>u("all"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${f==="all"?"bg-cyan-500/20 text-cyan-300 border border-cyan-500/40":"text-slate-400 hover:text-white"}`,children:"ALL"}),g.jsxs("button",{onClick:()=>u("custom"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="custom"?"bg-emerald-500/20 text-emerald-300 border border-emerald-500/40":"text-slate-400 hover:text-white"}`,children:[g.jsx(Zi,{className:"w-2.5 h-2.5 text-emerald-400"}),"CUSTOM"]}),g.jsxs("button",{onClick:()=>u("openrouter"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="openrouter"?"bg-purple-500/20 text-purple-300 border border-purple-500/40":"text-slate-400 hover:text-white"}`,children:[g.jsx(Ja,{className:"w-2.5 h-2.5"}),"OPENROUTER"]}),g.jsxs("button",{onClick:()=>u("ollama"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="ollama"?"bg-cyan-500/20 text-cyan-300 border border-cyan-500/40":"text-slate-400 hover:text-white"}`,children:[g.jsx(Zi,{className:"w-2.5 h-2.5"}),"OLLAMA"]}),g.jsxs("button",{onClick:()=>u("groq"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="groq"?"bg-amber-500/20 text-amber-300 border border-amber-500/40":"text-slate-400 hover:text-white"}`,children:[g.jsx(Zm,{className:"w-2.5 h-2.5"}),"GROQ"]})]}),g.jsxs("div",{className:"max-h-72 overflow-y-auto space-y-2 pr-1 custom-scrollbar",children:[E.length>0&&g.jsxs("div",{children:[g.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-emerald-400 uppercase flex items-center justify-between",children:[g.jsxs("span",{className:"flex items-center gap-1",children:[g.jsx(Zi,{className:"w-3 h-3 text-emerald-400"}),g.jsx("span",{children:"Custom OpenAI Endpoints"})]}),g.jsxs("span",{className:"text-[8px] px-1 py-0.2 rounded bg-emerald-950/80 border border-emerald-500/40 text-emerald-300 font-mono",children:[d.length," ",d.length===1?"MODEL":"MODELS"]})]}),g.jsx("div",{className:"space-y-1.5 mt-1",children:E.map(A=>{const L=_(A.id),G=A.models.some(j=>j.id&&j.id===t||j.name===t);return g.jsxs("div",{className:"rounded-xl border border-emerald-500/25 bg-slate-900/40 overflow-hidden transition-all",children:[g.jsxs("div",{onClick:j=>R(A.id,j),className:`w-full px-2.5 py-1.5 flex items-center justify-between cursor-pointer transition-all select-none ${G?"bg-emerald-950/60 hover:bg-emerald-950/80 text-emerald-200":"hover:bg-slate-800/60 text-slate-300"}`,children:[g.jsxs("div",{className:"flex items-center gap-1.5 min-w-0 truncate",children:[g.jsx(bb,{className:`w-3.5 h-3.5 text-emerald-400 transition-transform duration-200 flex-shrink-0 ${L?"rotate-90":""}`}),g.jsx(Zi,{className:"w-3 h-3 text-emerald-400 flex-shrink-0"}),g.jsx("span",{className:"font-semibold text-[11px] truncate text-slate-200",children:A.name}),g.jsx("span",{className:"text-[9px] px-1.5 py-0.2 rounded-full bg-emerald-950/80 border border-emerald-500/30 text-emerald-300 font-mono flex-shrink-0",children:A.models.length})]}),g.jsx("div",{className:"flex items-center gap-1 flex-shrink-0",children:G&&g.jsx("span",{className:"text-[8px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-bold",children:"ACTIVE"})})]}),L&&g.jsx("div",{className:"p-1 space-y-0.5 bg-slate-950/60 border-t border-emerald-500/15 animate-in fade-in duration-150",children:A.models.map(j=>{const k=j.id&&j.id===t||j.name===t,K=j.id||j.name;return g.jsxs("button",{onClick:()=>y(j),className:`w-full text-left pl-6 pr-2.5 py-1 rounded-lg flex items-center justify-between transition-all ${k?"bg-emerald-950/90 border border-emerald-500/60 text-emerald-200 shadow-sm shadow-emerald-950/40":"hover:bg-slate-900 text-slate-300 hover:text-white border border-transparent"}`,children:[g.jsxs("div",{className:"flex items-center gap-1.5 truncate",children:[g.jsx("span",{className:"text-emerald-400/50 text-[10px]",children:"•"}),g.jsx("span",{className:"font-mono text-[11px] truncate",children:K}),j.is_primary&&g.jsx("span",{className:"text-[8px] px-1 rounded bg-emerald-950 border border-emerald-500/30 text-emerald-400",children:"default"})]}),k&&g.jsx(Yn,{className:"w-3 h-3 text-emerald-400 flex-shrink-0"})]},j.id||j.name)})})]},A.id)})})]}),v.length>0&&g.jsxs("div",{children:[g.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-purple-400 uppercase flex items-center justify-between",children:[g.jsxs("span",{className:"flex items-center gap-1",children:[g.jsx(Ja,{className:"w-3 h-3 text-purple-400"}),g.jsx("span",{children:"OpenRouter Cloud (Free Models)"})]}),g.jsx("span",{className:"text-[8px] px-1 py-0.2 rounded bg-purple-950/80 border border-purple-500/40 text-purple-300 font-mono",children:"API LIVE"})]}),g.jsx("div",{className:"space-y-1 mt-0.5",children:v.map(A=>{const L=A.id&&A.id===t||A.name===t;return g.jsxs("button",{onClick:()=>y(A),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${L?"bg-purple-950/80 border border-purple-500/60 text-purple-200 shadow-md shadow-purple-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[g.jsxs("div",{className:"flex flex-col truncate pr-2",children:[g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsx("span",{className:"font-semibold truncate text-[11px]",children:A.name}),g.jsx("span",{className:"text-[8px] px-1 rounded bg-purple-900/60 text-purple-300 border border-purple-500/30",children:"OPENROUTER"})]}),A.description&&g.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:A.description})]}),L&&g.jsx(Yn,{className:"w-3.5 h-3.5 text-purple-400 flex-shrink-0"})]},A.id||A.name)})})]}),w.length>0&&g.jsxs("div",{className:"pt-1",children:[g.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-cyan-400 uppercase flex items-center justify-between",children:[g.jsxs("span",{className:"flex items-center gap-1",children:[g.jsx(Zi,{className:"w-3 h-3 text-cyan-400"}),g.jsx("span",{children:"Local Models (Ollama)"})]}),g.jsx("span",{className:"text-[8px] px-1 py-0.2 rounded bg-cyan-950/80 border border-cyan-500/40 text-cyan-300 font-mono",children:"OFFLINE"})]}),g.jsx("div",{className:"space-y-1 mt-0.5",children:w.map(A=>{const L=A.id&&A.id===t||A.name===t;return g.jsxs("button",{onClick:()=>y(A),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${L?"bg-cyan-950/80 border border-cyan-500/60 text-cyan-200 shadow-md shadow-cyan-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[g.jsxs("div",{className:"flex flex-col truncate pr-2",children:[g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsx("span",{className:"font-semibold truncate text-[11px]",children:A.name}),g.jsx("span",{className:"text-[8px] px-1 rounded bg-cyan-900/60 text-cyan-300 border border-cyan-500/30",children:"OLLAMA"})]}),A.description&&g.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:A.description})]}),L&&g.jsx(Yn,{className:"w-3.5 h-3.5 text-cyan-400 flex-shrink-0"})]},A.id||A.name)})})]}),M.length>0&&g.jsxs("div",{className:"pt-1",children:[g.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-amber-400 uppercase flex items-center justify-between",children:[g.jsxs("span",{className:"flex items-center gap-1",children:[g.jsx(Zm,{className:"w-3 h-3 text-amber-400"}),g.jsx("span",{children:"Cloud Ultra-Fast (Groq)"})]}),g.jsx("span",{className:"text-[8px] px-1 py-0.2 rounded bg-amber-950/80 border border-amber-500/40 text-amber-300 font-mono",children:"CLOUD"})]}),g.jsx("div",{className:"space-y-1 mt-0.5",children:M.map(A=>{const L=A.id&&A.id===t||A.name===t;return g.jsxs("button",{onClick:()=>y(A),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${L?"bg-amber-950/60 border border-amber-500/50 text-amber-200 shadow-md shadow-amber-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[g.jsxs("div",{className:"flex flex-col truncate pr-2",children:[g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsx("span",{className:"font-semibold truncate text-[11px]",children:A.name}),g.jsx("span",{className:"text-[8px] px-1 rounded bg-amber-900/60 text-amber-300 border border-amber-500/30",children:"GROQ"})]}),A.description&&g.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:A.description})]}),L&&g.jsx(Yn,{className:"w-3.5 h-3.5 text-amber-400 flex-shrink-0"})]},A.id||A.name)})})]}),x.length===0&&g.jsx("div",{className:"text-center py-6 text-slate-500 text-[11px]",children:"No models found matching your search."})]})]}),g.jsx(Kb,{isOpen:o,onClose:()=>c(!1),onProviderSaved:i,onActivateProvider:(A,L)=>n(A,L),currentProvider:m.provider})]})},Zb=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},Qb=({currentVoice:t,onSelectVoice:e})=>{const[n,i]=Q.useState(!1),[r,s]=Q.useState([]),[a,o]=Q.useState(()=>t||localStorage.getItem("friday_selected_voice")||"en-US-AriaNeural"),[c,l]=Q.useState("all"),h=Q.useRef(null);Q.useEffect(()=>{t&&o(t)},[t]),Q.useEffect(()=>{const m=Zb();fetch(`${m}/api/tts/voices`).then(y=>y.json()).then(y=>{y.voices&&s(y.voices),y.current_voice&&(o(y.current_voice),localStorage.setItem("friday_selected_voice",y.current_voice))}).catch(()=>{})},[]),Q.useEffect(()=>{const m=y=>{h.current&&!h.current.contains(y.target)&&i(!1)};return document.addEventListener("mousedown",m),()=>document.removeEventListener("mousedown",m)},[]);const f=async m=>{try{o(m),localStorage.setItem("friday_selected_voice",m),e&&e(m),await Qn("/api/tts/voice/switch",{voice_id:m}),i(!1)}catch(y){console.error("Error switching voice:",y)}},u=r.find(m=>m.id===a)||{name:a.replace("Neural","").replace("en-","").replace("US-","").replace("IN-",""),locale:"en"},p=r.filter(m=>c==="all"||m.category.toLowerCase().includes(c.toLowerCase()));return g.jsxs("div",{className:"relative font-mono select-none",ref:h,children:[g.jsxs("button",{type:"button",onClick:()=>i(!n),className:"flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-emerald-500/40 text-[11px] shadow-xl backdrop-blur-lg hover:border-emerald-400 hover:bg-slate-900/60 transition-all group",children:[g.jsx(dv,{className:"w-3.5 h-3.5 text-emerald-400 group-hover:scale-110 transition-transform"}),g.jsx("span",{className:"font-semibold text-slate-100 max-w-[120px] truncate",children:u.name}),g.jsx("span",{className:"text-[9px] px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-950/80 text-emerald-300 uppercase tracking-wider font-bold",children:u.locale||"TTS"}),g.jsx(Xs,{className:`w-3 h-3 text-slate-400 transition-transform duration-200 ${n?"rotate-180 text-emerald-400":""}`})]}),n&&g.jsxs("div",{className:"absolute right-0 mt-2 w-80 rounded-2xl bg-slate-950/95 border border-emerald-500/30 shadow-2xl backdrop-blur-2xl p-2.5 z-50 animate-in fade-in zoom-in-95 duration-150 text-xs",children:[g.jsxs("div",{className:"px-2 py-1 text-[10px] font-bold tracking-widest text-slate-400 uppercase border-b border-slate-800/80 mb-2 flex items-center justify-between",children:[g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsx($s,{className:"w-3 h-3 text-emerald-400"}),g.jsx("span",{children:"Select Voice Persona"})]}),g.jsxs("span",{className:"text-[9px] text-emerald-400/70 font-mono",children:[r.length," voices"]})]}),g.jsxs("div",{className:"flex items-center gap-1 mb-2 px-1",children:[g.jsx("button",{onClick:()=>l("all"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${c==="all"?"bg-emerald-500/20 text-emerald-300 border border-emerald-500/40":"text-slate-400 hover:text-white"}`,children:"ALL"}),g.jsx("button",{onClick:()=>l("indian"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${c==="indian"?"bg-orange-500/20 text-orange-300 border border-orange-500/40":"text-slate-400 hover:text-white"}`,children:"INDIAN (EN-IN)"}),g.jsx("button",{onClick:()=>l("us"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${c==="us"?"bg-cyan-500/20 text-cyan-300 border border-cyan-500/40":"text-slate-400 hover:text-white"}`,children:"US"}),g.jsx("button",{onClick:()=>l("british"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${c==="british"?"bg-purple-500/20 text-purple-300 border border-purple-500/40":"text-slate-400 hover:text-white"}`,children:"UK"})]}),g.jsx("div",{className:"max-h-60 overflow-y-auto space-y-1 pr-1 custom-scrollbar",children:p.map(m=>{const y=m.id===a,x=m.locale==="en-IN";return g.jsxs("button",{onClick:()=>f(m.id),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${y?"bg-emerald-950/80 border border-emerald-500/60 text-emerald-200 shadow-md shadow-emerald-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[g.jsxs("div",{className:"flex flex-col truncate pr-2",children:[g.jsxs("div",{className:"flex items-center gap-1.5",children:[g.jsx("span",{className:"font-semibold truncate text-[11px]",children:m.name}),g.jsxs("span",{className:`text-[8px] px-1 rounded border ${x?"bg-orange-950/80 border-orange-500/40 text-orange-300":"bg-slate-900 border-slate-700 text-slate-400"}`,children:[m.locale," • ",m.gender]})]}),m.description&&g.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:m.description})]}),y&&g.jsx(Yn,{className:"w-3.5 h-3.5 text-emerald-400 flex-shrink-0"})]},m.id)})})]})]})},Jb=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},eA=({isOpen:t,onClose:e,messages:n,onSendMessage:i,isListening:r,onToggleMic:s,currentModel:a="openai/gpt-oss-120b",onModelChange:o,currentVoice:c,onVoiceChange:l,availableModels:h})=>{const[f,u]=Q.useState(""),[p,m]=Q.useState([]),[y,x]=Q.useState(null),d=Q.useRef(null),v=h&&h.length>0?h:p;Q.useEffect(()=>{if(h&&h.length>0)return;const E=Jb();fetch(`${E}/api/models`).then(T=>T.json()).then(T=>{T.available_models&&m(T.available_models)}).catch(()=>{})},[h]),Q.useEffect(()=>{var E;(E=d.current)==null||E.scrollIntoView({behavior:"smooth"})},[n]);const w=E=>{E.preventDefault(),f.trim()&&(i(f),u(""))},M=(E,T)=>{navigator.clipboard.writeText(T),x(E),setTimeout(()=>x(null),2e3)};return t?g.jsxs("div",{className:"fixed inset-y-4 right-4 w-[430px] max-w-[95vw] glass-panel-glow rounded-3xl flex flex-col z-50 border border-cyan-500/30 overflow-hidden shadow-2xl animate-in slide-in-from-right duration-300",children:[g.jsxs("div",{className:"flex flex-col border-b border-cyan-500/20 bg-slate-950/80 p-4 gap-2.5",children:[g.jsxs("div",{className:"flex items-center justify-between",children:[g.jsxs("div",{className:"flex items-center space-x-2.5",children:[g.jsx("div",{className:"w-7 h-7 rounded-lg bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center",children:g.jsx(Km,{className:"w-4 h-4 text-cyan-400"})}),g.jsxs("div",{children:[g.jsxs("div",{className:"text-xs font-bold font-mono tracking-wider text-slate-100 flex items-center gap-1.5",children:["FRIDAY TELEMETRY",g.jsx("span",{className:"w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping"})]}),g.jsx("div",{className:"text-[10px] font-mono text-cyan-400/80",children:"Neural Workspace v2.0"})]})]}),g.jsx("button",{onClick:e,className:"p-1.5 rounded-xl hover:bg-slate-800/80 text-slate-400 hover:text-white transition-colors",children:g.jsx(jr,{className:"w-4 h-4"})})]}),g.jsxs("div",{className:"flex items-center justify-between pt-1 border-t border-slate-800/60",children:[g.jsxs("span",{className:"text-[11px] font-mono text-slate-400 flex items-center gap-1",children:[g.jsx($s,{className:"w-3 h-3 text-cyan-400"})," Model:"]}),g.jsx(ff,{currentModel:a,availableModels:v,onSelectModel:(E,T)=>o&&o(E,T)})]}),g.jsxs("div",{className:"flex items-center justify-between pt-1 border-t border-slate-800/60",children:[g.jsxs("span",{className:"text-[11px] font-mono text-slate-400 flex items-center gap-1",children:[g.jsx(dv,{className:"w-3 h-3 text-emerald-400"})," Voice:"]}),g.jsx(Qb,{currentVoice:c,onSelectVoice:l})]})]}),g.jsxs("div",{className:"flex-1 overflow-y-auto p-4 space-y-3 font-mono text-xs hologram-grid",children:[n.length===0?g.jsxs("div",{className:"text-center text-slate-500 py-16 flex flex-col items-center gap-2",children:[g.jsx(Km,{className:"w-8 h-8 text-slate-600 mb-1"}),g.jsx("span",{className:"text-xs",children:"No telemetry recorded yet."}),g.jsx("span",{className:"text-[11px] text-cyan-400/90 font-bold",children:'Say "Friday" or enter a query.'})]}):n.map(E=>g.jsxs("div",{className:`p-3.5 rounded-2xl transition-all relative group ${E.role==="user"?"bg-cyan-950/40 border border-cyan-500/30 text-cyan-100 ml-6 shadow-lg shadow-cyan-950/30":E.role==="tool"?"bg-purple-950/30 border border-purple-500/30 text-purple-200 shadow-md":"bg-slate-900/80 border border-slate-800/90 text-slate-200 mr-4 shadow-xl"}`,children:[g.jsxs("div",{className:"flex items-center justify-between text-[10px] text-slate-400 mb-1.5",children:[g.jsxs("span",{className:`uppercase font-bold tracking-wider flex items-center gap-1.5 ${E.role==="user"?"text-cyan-400":E.role==="tool"?"text-purple-400":"text-emerald-400"}`,children:[E.role==="tool"&&g.jsx(Wb,{className:"w-3 h-3 text-purple-400"}),E.role==="assistant"&&g.jsx($s,{className:"w-3 h-3 text-emerald-400"}),E.toolName||E.role]}),g.jsxs("div",{className:"flex items-center gap-2",children:[g.jsx("span",{children:E.timestamp}),g.jsx("button",{onClick:()=>M(E.id,E.text),className:"opacity-0 group-hover:opacity-100 transition-opacity p-0.5 hover:text-white",title:"Copy text",children:y===E.id?g.jsx(Yn,{className:"w-3 h-3 text-emerald-400"}):g.jsx(Rb,{className:"w-3 h-3"})})]})]}),g.jsx("p",{className:"whitespace-pre-wrap leading-relaxed select-text font-sans text-xs",children:E.text})]},E.id)),g.jsx("div",{ref:d})]}),g.jsxs("form",{onSubmit:w,className:"p-3.5 border-t border-slate-800/80 bg-slate-950/90 flex items-center gap-2",children:[g.jsx("button",{type:"button",onClick:s,className:`p-2.5 rounded-xl border transition-all ${r?"bg-rose-500/20 border-rose-500 text-rose-400 animate-pulse":"bg-slate-900 border-slate-800 text-slate-400 hover:text-white hover:border-slate-700"}`,children:g.jsx(Yl,{className:"w-4 h-4"})}),g.jsx("input",{type:"text",value:f,onChange:E=>u(E.target.value),placeholder:"Command Friday or type prompt...",className:"flex-1 bg-slate-900/90 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50 focus:ring-1 focus:ring-cyan-500/20 font-sans"}),g.jsx("button",{type:"submit",className:"p-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 text-white hover:from-cyan-500 hover:to-blue-500 transition-all shadow-lg shadow-cyan-500/25 hover:scale-105 active:scale-95",children:g.jsx(cv,{className:"w-4 h-4"})})]})]}):null},tA=({onAction:t})=>{const e=[{id:"screenshot",label:"Vision",title:"Screen Vision",icon:av,color:"hover:text-cyan-300 hover:border-cyan-500/40 hover:shadow-cyan-500/20"},{id:"weather",label:"Weather",title:"Local Weather",icon:Cb,color:"hover:text-amber-300 hover:border-amber-500/40 hover:shadow-amber-500/20"},{id:"crawl",label:"Tech Radar",title:"HN Tech Radar",icon:Ja,color:"hover:text-blue-300 hover:border-blue-500/40 hover:shadow-blue-500/20"},{id:"health",label:"Diagnostics",title:"System Diagnostics",icon:nv,color:"hover:text-emerald-300 hover:border-emerald-500/40 hover:shadow-emerald-500/20"},{id:"downloads",label:"Downloads",title:"Downloads Folder",icon:Pb,color:"hover:text-purple-300 hover:border-purple-500/40 hover:shadow-purple-500/20"},{id:"timer",label:"Timer",title:"1-Min Timer",icon:uf,color:"hover:text-yellow-300 hover:border-yellow-500/40 hover:shadow-yellow-500/20"},{id:"lock",label:"Lock",title:"Lock Workstation",icon:Db,color:"hover:text-rose-300 hover:border-rose-500/40 hover:shadow-rose-500/20"}];return g.jsx("div",{className:"flex items-center justify-center gap-1.5 p-1.5 rounded-2xl glass-panel border border-cyan-500/20 shadow-2xl backdrop-blur-xl max-w-full overflow-x-auto",children:e.map(n=>{const i=n.icon;return g.jsxs("button",{onClick:()=>t(n.id),title:n.title,className:`flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-950/70 border border-slate-800/80 text-slate-300 text-[11px] font-mono whitespace-nowrap shrink-0 transition-all duration-200 hover:scale-105 hover:bg-slate-900/90 shadow-md ${n.color}`,children:[g.jsx(i,{className:"w-3.5 h-3.5 shrink-0"}),g.jsx("span",{className:"whitespace-nowrap font-medium",children:n.label})]},n.id)})})},Qm=({pending:t,onConfirm:e,onCancel:n})=>t?g.jsx("div",{className:"fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm",role:"dialog","aria-modal":"true","aria-labelledby":"confirm-title",children:g.jsxs("div",{className:"w-full max-w-md mx-4 rounded-2xl border border-amber-500/40 bg-slate-900/95 shadow-2xl p-6",children:[g.jsxs("div",{className:"flex items-start gap-3",children:[g.jsx("div",{className:"p-2 rounded-full bg-amber-500/15 border border-amber-500/40",children:g.jsx(Gb,{className:"w-5 h-5 text-amber-400"})}),g.jsxs("div",{className:"flex-1",children:[g.jsx("h2",{id:"confirm-title",className:"text-sm font-bold text-amber-200 tracking-wide",children:"Confirm action"}),g.jsx("p",{className:"mt-2 text-xs text-slate-300 leading-relaxed",children:t.prompt}),g.jsxs("p",{className:"mt-2 text-[11px] font-mono text-slate-500 break-words",children:[t.tool,t.arguments&&Object.keys(t.arguments).length>0?`(${JSON.stringify(t.arguments)})`:"()"]})]})]}),g.jsxs("div",{className:"mt-5 flex items-center justify-end gap-2",children:[g.jsxs("button",{onClick:n,className:"flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-700 text-xs font-mono text-slate-300 hover:bg-slate-800 transition-all",children:[g.jsx(jr,{className:"w-3.5 h-3.5"}),"Cancel"]}),g.jsxs("button",{onClick:e,autoFocus:!0,className:"flex items-center gap-1.5 px-4 py-2 rounded-lg bg-amber-500/90 hover:bg-amber-400 text-slate-950 text-xs font-bold transition-all",children:[g.jsx(Yn,{className:"w-3.5 h-3.5"}),"Confirm"]})]})]})}):null,Jm=({message:t,onDismiss:e,autoHideMs:n=6e3})=>(Q.useEffect(()=>{if(!t)return;const i=setTimeout(e,n);return()=>clearTimeout(i)},[t,n,e]),t?g.jsx("div",{className:"fixed bottom-4 right-4 z-50 max-w-sm",role:"alert",children:g.jsxs("div",{className:"flex items-start gap-2.5 rounded-xl border border-rose-500/50 bg-rose-950/90 px-4 py-3 shadow-2xl backdrop-blur-md",children:[g.jsx(rv,{className:"w-4 h-4 text-rose-400 mt-0.5 flex-shrink-0"}),g.jsx("span",{className:"flex-1 text-xs text-rose-100 leading-relaxed",children:t}),g.jsx("button",{onClick:e,className:"text-rose-300 hover:text-white transition-colors","aria-label":"Dismiss error",children:g.jsx(jr,{className:"w-3.5 h-3.5"})})]})}):null),e0=({onAutopilotClick:t})=>{var s,a;const[e,n]=Q.useState(null);if(Q.useEffect(()=>{const o=c=>{c.detail&&c.detail.instruction&&n(c.detail)};return window.addEventListener("friday_guide_target",o),()=>{window.removeEventListener("friday_guide_target",o)}},[]),!e)return null;const i=e.rect||((s=e.target)==null?void 0:s.rect),r=((a=e.target)==null?void 0:a.name)||"Selected Element";return g.jsxs("div",{className:"fixed inset-0 pointer-events-none z-50 overflow-hidden animate-fade-in font-sans",children:[i&&i.w>0&&i.h>0&&g.jsxs("div",{className:"absolute border-2 border-cyan-400 rounded-lg pointer-events-auto shadow-[0_0_25px_rgba(6,182,212,0.6)] animate-pulse",style:{left:`${i.x}px`,top:`${i.y}px`,width:`${i.w}px`,height:`${i.h}px`,transition:"all 0.25s ease-out"},children:[g.jsx("div",{className:"absolute -top-1 -left-1 w-2.5 h-2.5 border-t-2 border-l-2 border-cyan-300"}),g.jsx("div",{className:"absolute -top-1 -right-1 w-2.5 h-2.5 border-t-2 border-r-2 border-cyan-300"}),g.jsx("div",{className:"absolute -bottom-1 -left-1 w-2.5 h-2.5 border-b-2 border-l-2 border-cyan-300"}),g.jsx("div",{className:"absolute -bottom-1 -right-1 w-2.5 h-2.5 border-b-2 border-r-2 border-cyan-300"}),g.jsxs("div",{className:"absolute -top-7 left-0 transform -translate-y-full bg-slate-950/90 text-cyan-300 border border-cyan-500/50 px-2 py-0.5 rounded text-[10px] font-mono whitespace-nowrap shadow-md backdrop-blur-md flex items-center gap-1",children:[g.jsx(zb,{className:"w-3 h-3 text-cyan-400 animate-spin"}),g.jsx("span",{children:r})]})]}),g.jsxs("div",{className:"absolute top-6 left-1/2 transform -translate-x-1/2 pointer-events-auto bg-slate-900/95 border border-cyan-500/40 rounded-2xl p-4 shadow-2xl backdrop-blur-xl max-w-md w-full animate-slide-down flex flex-col gap-2.5",children:[g.jsxs("div",{className:"flex items-center justify-between border-b border-cyan-500/20 pb-2",children:[g.jsxs("div",{className:"flex items-center gap-2 text-cyan-400 font-mono text-xs font-semibold",children:[g.jsx($s,{className:"w-3.5 h-3.5"}),g.jsx("span",{children:"FRIDAY VISUAL CO-PILOT"})]}),g.jsx("button",{onClick:()=>n(null),className:"text-slate-400 hover:text-slate-200 transition-colors",title:"Dismiss guide",children:g.jsx(jr,{className:"w-3.5 h-3.5"})})]}),g.jsx("p",{className:"text-sm font-medium text-slate-100 leading-snug",children:e.instruction}),e.note&&g.jsx("p",{className:"text-[11px] font-mono text-cyan-300/80",children:e.note}),g.jsxs("div",{className:"flex items-center justify-end gap-2 pt-1",children:[t&&r&&g.jsxs("button",{onClick:()=>{t(r),n(null)},className:"flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-mono text-xs font-bold transition-all shadow-md active:scale-95",children:[g.jsx(Fb,{className:"w-3 h-3"}),g.jsx("span",{children:"Do it for me (Autopilot)"})]}),g.jsxs("button",{onClick:()=>n(null),className:"flex items-center gap-1 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-mono text-xs transition-all",children:[g.jsx(Yn,{className:"w-3 h-3 text-emerald-400"}),g.jsx("span",{children:"Got it"})]})]})]})]})},t0=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t};function nA(){const[t,e]=Q.useState(()=>localStorage.getItem("friday_selected_model")||"friday:latest"),[n,i]=Q.useState(()=>localStorage.getItem("friday_selected_voice")||"en-US-AriaNeural"),[r,s]=Q.useState([]),[a,o]=Q.useState([]),c=Q.useCallback(async()=>{var u,p;const f=t0();try{const y=await(await fetch(`${f}/api/models`)).json();y.available_models&&s(y.available_models),(u=y.current)!=null&&u.model&&(e(y.current.model),localStorage.setItem("friday_selected_model",y.current.model)),(p=y.current)!=null&&p.provider&&localStorage.setItem("friday_selected_provider",y.current.provider)}catch(m){console.error("Failed to refresh models:",m)}},[]);Q.useEffect(()=>{let f=!0;const u=t0();return fetch(`${u}/api/models`).then(p=>p.json()).then(p=>{var m,y;f&&(p.available_models&&s(p.available_models),(m=p.current)!=null&&m.model&&(e(p.current.model),localStorage.setItem("friday_selected_model",p.current.model)),(y=p.current)!=null&&y.provider&&localStorage.setItem("friday_selected_provider",p.current.provider))}).catch(()=>{}),fetch(`${u}/api/tts/voices`).then(p=>p.json()).then(p=>{f&&(p.voices&&o(p.voices),p.current_voice&&(i(p.current_voice),localStorage.setItem("friday_selected_voice",p.current_voice)))}).catch(()=>{}),()=>{f=!1}},[]);const l=Q.useCallback(async(f,u)=>{e(f),localStorage.setItem("friday_selected_model",f),localStorage.setItem("friday_selected_provider",u);try{await Qn("/api/settings",{model:f,provider:u}),await c()}catch(p){console.error("Failed to persist model switch:",p)}},[c]),h=Q.useCallback(async f=>{i(f),localStorage.setItem("friday_selected_voice",f);try{await Qn("/api/tts/voice/switch",{voice:f})}catch(u){console.error("Failed to persist voice switch:",u)}},[]);return{currentModel:t,currentVoice:n,availableModels:r,availableVoices:a,setCurrentModel:e,setCurrentVoice:i,selectModel:l,selectVoice:h,refreshModels:c}}function iA({isVoiceActive:t=!1,onModelSwitched:e,onVoiceSwitched:n,onTtsStarted:i,onTtsChunkStarted:r,onTtsFinished:s,onTtsCancelled:a,onWakeDetected:o}={}){const[c,l]=Q.useState("idle"),[h,f]=Q.useState([]),[u,p]=Q.useState(!1),m=Q.useRef(null),y=Q.useRef(!1),x=Q.useRef(""),d=Q.useRef(null),v=Q.useRef(e),w=Q.useRef(n),M=Q.useRef(t),E=Q.useRef(i),T=Q.useRef(r),C=Q.useRef(s),_=Q.useRef(a),R=Q.useRef(o);return Q.useEffect(()=>{v.current=e,w.current=n,M.current=t,E.current=i,T.current=r,C.current=s,_.current=a,R.current=o},[e,n,t,i,r,s,a,o]),Q.useEffect(()=>{let P=null,A=!0;const L=async(G=!1)=>{if(A)try{const j=await qb(G);if(!A)return;const k=new WebSocket(j);m.current=k,k.onopen=()=>{A&&(p(!0),console.log("[HUD WS] Connected to FRIDAY backend"))},k.onmessage=K=>{var B,U,X,ee,ie,oe,Ve,Oe,He,Z,ae,se,he,Te,_e,Qe,Ue,qe,q,pe,ke,je,$e;if(A)try{const be=JSON.parse(K.data),at=new Date().toLocaleTimeString(),ze=be.type||be.event;if(ze==="tts_start"||ze==="tts_started"){y.current=!0,clearTimeout(d.current),l("speaking");const D=((B=be.data)==null?void 0:B.text)||"";D&&(x.current=D.toLowerCase().trim()),(X=E.current)==null||X.call(E,((U=be.data)==null?void 0:U.session_id)||"",D)}else if(ze==="tts_chunk_started"){y.current=!0,l("speaking");const D=(((ee=be.data)==null?void 0:ee.text)||"").toLowerCase().trim();D&&(x.current=x.current?`${x.current} ${D}`:D),(oe=T.current)==null||oe.call(T,((ie=be.data)==null?void 0:ie.session_id)||"",D)}else if(ze==="tts_end"||ze==="tts_finished"||ze==="tts_cancelled"||ze==="voice.barge_in")clearTimeout(d.current),y.current=!1,l(M.current?"listening":"idle"),ze==="tts_cancelled"||ze==="voice.barge_in"?(Oe=_.current)==null||Oe.call(_,((Ve=be.data)==null?void 0:Ve.session_id)||""):(Z=C.current)==null||Z.call(C,((He=be.data)==null?void 0:He.session_id)||"");else if(ze==="agent_processing")l("thinking");else if(ze==="model_switched")(ae=be.data)!=null&&ae.model&&v.current&&v.current(be.data.model,be.data.provider||"");else if(ze==="voice_switched")(se=be.data)!=null&&se.voice_id&&w.current&&w.current(be.data.voice_id);else if(ze==="tool_call"){l("thinking");const D=((he=be.data)==null?void 0:he.name)||((Te=be.data)==null?void 0:Te.tool)||"tool",ue=((_e=be.data)==null?void 0:_e.arguments)||{};f(de=>[...de,{id:`tool-${Date.now()}`,role:"tool",toolName:D,text:`Tool: ${D}(${JSON.stringify(ue)})`,timestamp:at}])}else if(ze==="tool_result"){const D=((Qe=be.data)==null?void 0:Qe.name)||((Ue=be.data)==null?void 0:Ue.tool)||"tool",ue=((qe=be.data)==null?void 0:qe.result)!==void 0?be.data.result:be.data;f(de=>[...de,{id:`res-${Date.now()}`,role:"tool",toolName:D,text:`Result: ${JSON.stringify(ue).slice(0,250)}`,timestamp:at}])}else if(ze==="task_progress")l("thinking");else if(ze==="task_failed"){const D=((q=be.data)==null?void 0:q.error)||"Task execution failed",ue=((pe=be.data)==null?void 0:pe.failure_type)||"UNKNOWN";f(de=>[...de,{id:`fail-${Date.now()}`,role:"assistant",text:`[Error: ${ue}] ${D}`,timestamp:at}])}else if(ze==="agent_response"||ze==="response"||ze==="agent_completed"){const D=((ke=be.data)==null?void 0:ke.text)||((je=be.data)==null?void 0:je.response)||"";D&&(x.current=D.toLowerCase().trim(),f(ue=>ue.length>0&&ue[ue.length-1].role==="assistant"&&ue[ue.length-1].text===D?ue:[...ue,{id:`resp-${Date.now()}`,role:"assistant",text:D,timestamp:at}]))}else ze==="wake_detected"?(l("listening"),($e=R.current)==null||$e.call(R)):ze==="timer_created"||ze==="timer_cancelled"||ze==="timer_expired"||ze==="reminder_alert"?window.dispatchEvent(new CustomEvent("friday_timer_event",{detail:{type:ze,data:be.data||be}})):ze==="guide_target"&&window.dispatchEvent(new CustomEvent("friday_guide_target",{detail:be.data||be}))}catch(be){console.error("[HUD WS] Error processing message:",be)}},k.onclose=()=>{A&&(p(!1),clearTimeout(P),P=setTimeout(()=>L(!0),3e3))},k.onerror=()=>{A&&p(!1)}}catch{if(!A)return;p(!1),clearTimeout(P),P=setTimeout(L,3e3)}};return L(),()=>{A=!1,clearTimeout(P),clearTimeout(d.current),m.current&&(m.current.onclose=null,m.current.onerror=null,m.current.onmessage=null,m.current.onopen=null,m.current.close(),m.current=null)}},[]),{state:c,setState:l,messages:h,setMessages:f,isWsConnected:u,isSpeakingRef:y,lastSpokenTextRef:x,ttsCooldownTimerRef:d}}const rA=new Set(["a","an","the","and","or","in","on","at","to","for","of","is","it","my","your","i"]),sA=new Set(["open","play","stop","cancel","pause","resume","mute","unmute","close","what","how","who","time"]);class aA{constructor(){bt(this,"spokenHistory",[]);bt(this,"activeTtsChunk","");bt(this,"lastTtsEndTime",0)}setActiveTtsChunk(e){this.activeTtsChunk=(e||"").toLowerCase().trim()}notifyTtsFinished(){this.lastTtsEndTime=Date.now(),this.activeTtsChunk=""}registerSpokenText(e){if(!e||!e.trim())return;const n=e.trim(),i=this.normalize(n);if(!i)return;const r=Date.now(),s=this.getMeaningfulTokens(i),a=new Set(s),o=this.extractBigrams(s);this.spokenHistory.push({text:i,tokens:s,tokenSet:a,bigrams:o,timestamp:r});const c=n.split(/[.!?:\n]+/).map(l=>l.trim()).filter(l=>l.length>5);for(const l of c){const h=this.normalize(l);if(h.length>5){const f=this.getMeaningfulTokens(h);this.spokenHistory.push({text:h,tokens:f,tokenSet:new Set(f),bigrams:this.extractBigrams(f),timestamp:r})}}this.purgeExpired(r)}evaluate(e,n=!1){if(!e||!e.trim())return{isEcho:!1,reason:"empty",confidence:0};let i=this.normalize(e);if(!i)return{isEcho:!1,reason:"normalized_empty",confidence:0};const r=["friday","hey friday","hi friday","ok friday","okay friday"];for(const h of r)if(i.startsWith(h)){const f=i.slice(h.length).trim();if(f.length>3)i=f;else return{isEcho:!1,reason:"wake_prefix",confidence:0}}const s=this.getMeaningfulTokens(i);if(s.length===0)return{isEcho:!1,reason:"no_tokens",confidence:0};const a=s.length<=3;if(a&&s.some(h=>sA.has(h))){for(const h of this.spokenHistory)if(i.length>=12&&h.text.includes(i))return{isEcho:!0,reason:"exact_short_substring",confidence:.95};return{isEcho:!1,reason:"short_command_shield",confidence:0}}const o=Date.now();this.purgeExpired(o);const c=o-this.lastTtsEndTime<2e3;if(!n&&!c)return{isEcho:!1,reason:"speaker_silent",confidence:0};new Set(s);const l=this.extractBigrams(s);if(n&&this.activeTtsChunk){const h=this.normalize(this.activeTtsChunk);if(h&&i.length>=6&&h.includes(i))return{isEcho:!0,reason:"active_tts_chunk_match",confidence:.98}}for(const h of this.spokenHistory){if(i.length>=8&&h.text.includes(i))return{isEcho:!0,reason:"history_substring",confidence:.9};if(l.size>0&&h.bigrams.size>0){let y=0;for(const x of l)h.bigrams.has(x)&&y++;if(y>=2||l.size===1&&y===1&&!a)return{isEcho:!0,reason:"bigram_overlap",confidence:.85}}let f=0;for(const y of s)if(h.tokenSet.has(y))f++;else for(const x of h.tokenSet)if(this.stemsMatch(y,x)){f++;break}const u=f/s.length,p=a?2:3,m=a?.5:.38;if(f>=p&&u>=m)return{isEcho:!0,reason:"token_overlap",confidence:u}}return{isEcho:!1,reason:"no_match",confidence:0}}normalize(e){return(e||"").toLowerCase().replace(/[^a-z0-9\s]/g," ").replace(/\s+/g," ").trim()}getMeaningfulTokens(e){return e.split(" ").filter(n=>n.length>1&&!rA.has(n))}extractBigrams(e){const n=new Set;if(e.length<2)return n;for(let i=0;i<e.length-1;i++)n.add(`${e[i]} ${e[i+1]}`);return n}stemsMatch(e,n){if(e===n)return!0;const i=Math.min(e.length,n.length);if(i>=4&&e.slice(0,4)===n.slice(0,4)){let r=0;for(let s=0;s<i&&e[s]===n[s];s++)r++;return r>=4&&Math.abs(e.length-n.length)<=3}return!1}purgeExpired(e){this.spokenHistory=this.spokenHistory.filter(n=>e-n.timestamp<45e3)}}const Rn=new aA,oA=`
class PcmProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    const targetRate = (options && options.processorOptions && options.processorOptions.targetRate) || 16000;
    this.ratio = sampleRate / targetRate;
    this.acc = 0;
    this.carry = [];
  }
  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    if (!ch || !ch.length) return true;

    const input = this.carry.length ? Float32Array.from([...this.carry, ...ch]) : ch;
    let sumSq = 0;

    if (this.ratio <= 1.001) {
      const out = new Int16Array(input.length);
      for (let i = 0; i < input.length; i++) {
        const s = Math.max(-1, Math.min(1, input[i]));
        out[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
        sumSq += s * s;
      }
      this.carry = [];
      this.port.postMessage({ buffer: out.buffer, level: Math.sqrt(sumSq / input.length) }, [out.buffer]);
      return true;
    }

    const outLen = Math.floor((input.length - this.acc) / this.ratio);
    if (outLen <= 0) { this.carry = Array.from(input); return true; }
    const out = new Int16Array(outLen);
    let pos = this.acc;
    for (let i = 0; i < outLen; i++) {
      const start = Math.floor(pos);
      const end = Math.min(input.length, Math.floor(pos + this.ratio));
      let sum = 0;
      for (let j = start; j < end; j++) sum += input[j];
      const s = Math.max(-1, Math.min(1, sum / Math.max(1, end - start)));
      out[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
      sumSq += s * s;
      pos += this.ratio;
    }
    const consumed = Math.floor(pos);
    this.acc = pos - consumed;
    this.carry = consumed < input.length ? Array.from(input.subarray(consumed)) : [];
    this.port.postMessage({ buffer: out.buffer, level: Math.sqrt(sumSq / outLen) }, [out.buffer]);
    return true;
  }
}
registerProcessor('pcm-processor', PcmProcessor);
`;async function lA(t,e){const n=window.AudioContext||window.webkitAudioContext,i=new n;i.state==="suspended"&&await i.resume();const r=i.createMediaStreamSource(t);let s=null,a=null,o=null;try{const l=new Blob([oA],{type:"application/javascript"});o=URL.createObjectURL(l),await i.audioWorklet.addModule(o),s=new AudioWorkletNode(i,"pcm-processor",{processorOptions:{targetRate:16e3}}),s.port.onmessage=f=>{if(f.data&&f.data.buffer){const u=new Uint8Array(f.data.buffer);e(u,f.data.level||0)}};const h=i.createGain();h.gain.value=0,r.connect(s),s.connect(h),h.connect(i.destination)}catch(l){console.warn("[PcmAudioPipeline] AudioWorklet not supported, using ScriptProcessor fallback:",l),a=i.createScriptProcessor(4096,1,1);const f=i.sampleRate/16e3;a.onaudioprocess=p=>{const m=p.inputBuffer.getChannelData(0);let y=0;const x=Math.floor(m.length/f),d=new Int16Array(x);for(let M=0;M<x;M++){const E=Math.floor(M*f),T=Math.max(-1,Math.min(1,m[E]||0));d[M]=T<0?T*32768:T*32767,y+=T*T}const v=new Uint8Array(d.buffer),w=Math.sqrt(y/x);e(v,w)};const u=i.createGain();u.gain.value=0,r.connect(a),a.connect(u),u.connect(i.destination)}return{context:i,stream:t,stop:()=>{try{s&&(s.port.onmessage=null,s.disconnect()),a&&(a.onaudioprocess=null,a.disconnect()),r.disconnect(),i.state!=="closed"&&i.close().catch(()=>{}),o&&URL.revokeObjectURL(o),t.getTracks().forEach(l=>l.stop())}catch{}}}}function cA(t,e=16e3,n=1){let i=0;for(let c=0;c<t.length;c++)i+=t[c].byteLength;const r=new ArrayBuffer(44+i),s=new DataView(r);s.setUint32(0,1380533830,!1),s.setUint32(4,36+i,!0),s.setUint32(8,1463899717,!1),s.setUint32(12,1718449184,!1),s.setUint32(16,16,!0),s.setUint16(20,1,!0),s.setUint16(22,n,!0),s.setUint32(24,e,!0),s.setUint32(28,e*n*2,!0),s.setUint16(32,n*2,!0),s.setUint16(34,16,!0),s.setUint32(36,1684108385,!1),s.setUint32(40,i,!0);const a=new Uint8Array(r,44);let o=0;for(let c=0;c<t.length;c++)a.set(t[c],o),o+=t[c].byteLength;return new Blob([r],{type:"audio/wav"})}class uA{constructor(e){bt(this,"session",{state:"IDLE",listening:!1,ttsPlaying:!1,userSpeechDetected:!1,bargeInCount:0});bt(this,"recognizer",null);bt(this,"isRecognizing",!1);bt(this,"options");bt(this,"isMounted",!0);bt(this,"silenceTimer",null);bt(this,"sleepTimer",null);bt(this,"isAwake",!1);bt(this,"lastDispatchedText","");bt(this,"lastDispatchedTime",0);bt(this,"lastWakeTime",0);bt(this,"wakeTtlMs",12e3);bt(this,"pcmPipeline",null);bt(this,"pcmAudioChunks",[]);bt(this,"isLocalRecording",!1);bt(this,"isSpeakingLocally",!1);bt(this,"isPttHeld",!1);bt(this,"lastSpeechTime",0);this.options=e}updateCallbacks(e){this.options={...this.options,...e}}getSession(){return{...this.session}}initSpeechRecognition(){const e=window.SpeechRecognition||window.webkitSpeechRecognition;if(!e)return console.info("[VoiceSessionController] SpeechRecognition API not available; initializing Local Whisper fallback."),this.startLocalWhisper(),!0;const n=new e;return n.continuous=!0,n.interimResults=!0,n.maxAlternatives=1,n.lang=navigator.language||"en-US",n.onstart=()=>{this.isRecognizing=!0,console.log("[VoiceSessionController] SpeechRecognition started successfully.")},n.onaudiostart=()=>{console.log("[VoiceSessionController] Microphone audio stream active.")},n.onspeechstart=()=>{console.log("[VoiceSessionController] Speech detected by microphone.")},n.onresult=i=>{let r="",s="";for(let o=i.resultIndex;o<i.results.length;++o)i.results[o].isFinal?s+=i.results[o][0].transcript:r+=i.results[o][0].transcript;const a=this.cleanIndianEnglish((s||r).trim());a&&this.handleIncomingSpeech(a,!!s.trim())},n.onerror=i=>{const r=(i==null?void 0:i.error)||i;console.warn("[VoiceSessionController] STT notice:",r),r==="not-allowed"?(alert("Microphone permission denied. Please allow microphone access in your browser address bar."),this.setVoiceActive(!1)):(r==="network"||r==="audio-capture"||r==="service-not-allowed")&&(console.info("[VoiceSessionController] WebSpeech network error; switching to Local Whisper audio recorder..."),this.startLocalWhisper())},n.onend=()=>{this.isRecognizing=!1,console.log("[VoiceSessionController] SpeechRecognition ended."),this.session.listening&&this.isMounted&&setTimeout(()=>{if(this.session.listening&&this.isMounted&&!this.isRecognizing&&this.recognizer)try{this.recognizer.start()}catch(i){console.debug("[VoiceSessionController] Restart notice:",i)}},80)},this.recognizer=n,!0}getIsAwake(){return this.isAwake}setAwake(e){this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.isAwake=e,e?(this.lastWakeTime=Date.now(),this.sleepTimer=setTimeout(()=>{this.session.state!=="SPEAKING"&&this.session.state!=="PROCESSING"&&(console.log("[VoiceSessionController] Conversational window expired (~12s). Returning to sleep."),this.setAwake(!1))},this.wakeTtlMs),!this.session.ttsPlaying&&this.session.state!=="PROCESSING"&&this.updateState("LISTENING")):(console.log("[VoiceSessionController] FRIDAY is now in STANDBY (sleeping). Awaiting wake word."),!this.session.ttsPlaying&&this.session.state!=="PROCESSING"&&this.updateState("IDLE"))}renewWakeWindow(){this.isAwake&&(this.lastWakeTime=Date.now(),this.sleepTimer&&clearTimeout(this.sleepTimer),this.sleepTimer=setTimeout(()=>{this.session.state!=="SPEAKING"&&this.session.state!=="PROCESSING"&&(console.log("[VoiceSessionController] Conversational window expired (~12s). Returning to sleep."),this.setAwake(!1))},this.wakeTtlMs))}async setVoiceActive(e){if(this.session.listening=e,e){try{navigator.mediaDevices&&navigator.mediaDevices.getUserMedia&&(await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:!0,noiseSuppression:!0,autoGainControl:!0}})).getTracks().forEach(i=>i.stop())}catch(n){console.warn("[VoiceSessionController] getUserMedia error:",n),alert("Could not access microphone. Please allow microphone permissions in your browser."),this.session.listening=!1,this.updateState("IDLE");return}if(this.recognizer||this.initSpeechRecognition(),this.recognizer&&!this.isRecognizing)try{this.recognizer.start()}catch(n){console.warn("[VoiceSessionController] start error:",n)}this.setAwake(!0),this.updateState("LISTENING")}else{if(this.setAwake(!1),this.stopLocalWhisper(),this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null),this.recognizer&&this.isRecognizing)try{this.recognizer.stop()}catch{}this.isRecognizing=!1,this.options.onTranscriptChange(""),this.updateState(this.session.ttsPlaying?"SPEAKING":"IDLE")}}dispatchVoiceCommand(e,n=null){var o;const i=(e||"").trim();if(!i)return;const r=Date.now(),s=i.toLowerCase().trim(),a=(this.lastDispatchedText||"").toLowerCase().trim();if(this.lastDispatchedText&&r-this.lastDispatchedTime<3500&&(s===a||s.startsWith(a)||a.startsWith(s)||s.includes(a)&&a.length>5||a.includes(s)&&s.length>5)){console.log("[VoiceSessionController] Duplicate speech event ignored:",i);return}if(this.lastDispatchedText=i,this.lastDispatchedTime=r,this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null),this.options.onTranscriptChange(""),this.setAwake(!0),n){const l=i.toLowerCase().indexOf(n);let h="";l!==-1&&(h=i.substring(l+n.length).replace(/^[,\s.!?-]+/,"").trim()),h?(console.log("[VoiceSessionController] Wake word + command detected. Dispatching command:",h),this.options.onVoiceCommand(h)):(console.log("[VoiceSessionController] Wake word alone detected. Dispatching wake greeting."),this.options.onVoiceCommand("Hey Friday"))}else console.log("[VoiceSessionController] Follow-up voice turn dispatched:",i),this.options.onVoiceCommand(i);try{(o=this.recognizer)==null||o.abort()}catch{}}handleIncomingSpeech(e,n,i=!1){const r=e.toLowerCase().trim();if(["stop","shut up","be quiet","cancel","halt","quiet","silence","never mind","nevermind","forget it","that's enough","thats enough","that is enough","enough","okay that's enough","ok that's enough","okay stop","ok stop","stop talking","please stop","alright that's enough","that will do","that'll do","hush","shh","shut down","cut it out","stop it"].some(d=>r===d||r.endsWith(` ${d}`)||r.startsWith(`${d} `)||r.includes(` ${d} `))||/\b(that'?s enough|that is enough|stop talking|be quiet|shut up)\b/i.test(r)){console.log("[VoiceSessionController] Fast hard stop recognized:",r),this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null),this.triggerBargeIn("stop_phrase"),this.options.onTranscriptChange("");return}if(["pause","hold on","wait a second","wait a minute","hold up"].some(d=>r===d||r.startsWith(`${d} `)||r.endsWith(` ${d}`))&&this.session.ttsPlaying&&(console.log("[VoiceSessionController] Pause phrase over active speech. Silencing speakers."),this.triggerBargeIn("pause_phrase")),["go to sleep","sleep friday","goodbye friday","bye friday","standby friday","friday sleep"].some(d=>r===d||r.includes(d))&&this.isAwake){console.log("[VoiceSessionController] Explicit sleep phrase recognized. Going to sleep."),this.setAwake(!1),this.options.onTranscriptChange("");return}if(Rn.evaluate(e,this.session.ttsPlaying).isEcho)return;const u=["hey friday","hi friday","ok friday","okay friday","friday","yo friday","hello friday"];let p=null;const m=r.replace(/[,\.:!?-]+/g," ").replace(/\s+/g," ").trim();for(const d of u)if(m===d||m.startsWith(d+" ")){p=d;break}if(!p)for(const d of u){const v=m.indexOf(d);if(v!==-1&&(v===0||m[v-1]===" ")){p=d;break}}const y=Date.now(),x=this.isAwake&&y-this.lastWakeTime<this.wakeTtlMs;if(this.session.ttsPlaying){if(!p&&!x){console.log("[VoiceSessionController] Mic bleed/noise while TTS playing suppressed (no wake word, not awake):",e);return}console.log("[VoiceSessionController] Authorized user barged in over TTS:",e),this.triggerBargeIn("speech_onset"),this.setAwake(!0)}if(p)this.setAwake(!0),this.options.onTranscriptChange(e);else if(x||i)this.setAwake(!0),this.renewWakeWindow(),this.options.onTranscriptChange(e);else{this.isAwake&&this.setAwake(!1),this.updateState(this.session.ttsPlaying?"SPEAKING":"IDLE"),e.length>2&&(this.options.onTranscriptChange('Say "Hey Friday" to wake...'),this.silenceTimer&&clearTimeout(this.silenceTimer),this.silenceTimer=setTimeout(()=>{this.options.onTranscriptChange("")},1800));return}if(n&&e.trim().length>0)this.dispatchVoiceCommand(e,p);else if(e.trim().length>0){this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null);const v=!!(p&&(m===p||m.replace(p,"").trim().length===0))?1400:650;this.silenceTimer=setTimeout(()=>{this.session.listening&&this.isMounted&&e.trim().length>0&&(console.log("[VoiceSessionController] Silence pause detected; fast finalizing speech."),this.dispatchVoiceCommand(e,p))},v)}}triggerBargeIn(e="user_speech"){this.session.bargeInCount++,this.session.ttsPlaying=!1,Rn.setActiveTtsChunk(""),df(e==="stop_phrase"),this.setAwake(!0),this.updateState("BARGE_IN"),setTimeout(()=>{this.session.listening&&this.isAwake?this.updateState("LISTENING"):this.updateState("IDLE")},80)}onTtsStarted(e,n){this.session.ttsPlaying=!0,this.session.currentTtsSessionId=e,this.session.lastAssistantText=n,Rn.registerSpokenText(n),Rn.setActiveTtsChunk(n),this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.updateState("SPEAKING")}onTtsChunkStarted(e,n){this.session.ttsPlaying=!0,this.session.currentTtsSessionId=e,Rn.setActiveTtsChunk(n),Rn.registerSpokenText(n)}onTtsFinished(e){(this.session.currentTtsSessionId===e||!e)&&(this.session.ttsPlaying=!1,this.session.currentTtsSessionId=void 0,Rn.notifyTtsFinished(),this.isAwake?(this.renewWakeWindow(),this.updateState("LISTENING")):this.updateState("IDLE"))}onTtsCancelled(e){this.session.ttsPlaying=!1,this.session.currentTtsSessionId=void 0,Rn.notifyTtsFinished(),this.isAwake?(this.renewWakeWindow(),this.updateState("LISTENING")):this.updateState("IDLE")}onWakeDetected(){this.setAwake(!0)}onAgentProcessing(){this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.updateState("PROCESSING")}onAgentCompleted(e){Rn.registerSpokenText(e),this.session.ttsPlaying||(this.isAwake?(this.renewWakeWindow(),this.updateState("LISTENING")):this.updateState("IDLE"))}updateState(e){this.session.state=e,this.options.onStateChange(e)}cleanIndianEnglish(e){let n=e||"";return n=n.replace(/\b(u\s*tube|you\s*tube|ytube)\b/gi,"YouTube"),n=n.replace(/\b(whats\s*app|whatsaap|whatapp)\b/gi,"WhatsApp"),n=n.replace(/\b(v\s*s\s*code|visual\s*studio\s*code)\b/gi,"VS Code"),n=n.replace(/\b(fraiday|fridey|frieday|priday)\b/gi,"Friday"),n=n.replace(/\b(google\s*crome|crome)\b/gi,"Google Chrome"),n}async startLocalWhisper(){if(!this.isLocalRecording)try{const e=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:!0,noiseSuppression:!0,autoGainControl:!0}});this.isLocalRecording=!0;const n=.032,i=650,r=3;let s=0,a=[];this.pcmPipeline=await lA(e,(o,c)=>{var h,f;if(!this.session.listening||!this.isMounted)return;(f=(h=this.options).onAudioLevel)==null||f.call(h,c);const l=Date.now();if(this.isPttHeld){this.pcmAudioChunks.push(o);return}c>n?(s+=1,this.lastSpeechTime=l,!this.isSpeakingLocally&&s>=2&&(this.isSpeakingLocally=!0,this.pcmAudioChunks=[...a],a=[],this.options.onTranscriptChange("Listening..."),this.updateState("LISTENING")),this.isSpeakingLocally?this.pcmAudioChunks.push(o):(a.push(o),a.length>r&&a.shift())):(s=0,this.isSpeakingLocally?(this.pcmAudioChunks.push(o),l-this.lastSpeechTime>i&&(this.isSpeakingLocally=!1,a=[],this.sendPcmChunksToBackend())):(a.push(o),a.length>r&&a.shift()))}),console.log("[VoiceSessionController] Ultra-Fast 16kHz PCM AudioWorklet online.")}catch(e){console.warn("[VoiceSessionController] Could not start PCM Audio Pipeline:",e),this.isLocalRecording=!1}}async sendPcmChunksToBackend(e=!1){if(this.pcmAudioChunks.length===0)return;const n=[...this.pcmAudioChunks];this.pcmAudioChunks=[];let i=0;for(let s=0;s<n.length;s++)i+=n[s].byteLength;if(i<1e4){this.updateState(this.session.ttsPlaying?"SPEAKING":"IDLE");return}const r=cA(n,16e3,1);this.options.onTranscriptChange("Transcribing voice..."),this.updateState("PROCESSING");try{let s=await ki();const a=this.options.getApiBase(),o={"Content-Type":"audio/wav"};s&&(o["X-Friday-Token"]=s);const c=s?`${a}/api/voice/transcribe?token=${encodeURIComponent(s)}`:`${a}/api/voice/transcribe`;let l=await fetch(c,{method:"POST",headers:o,body:r});if(l.status===401||l.status===403){s=await ki(!0),s&&(o["X-Friday-Token"]=s);const h=s?`${a}/api/voice/transcribe?token=${encodeURIComponent(s)}`:`${a}/api/voice/transcribe`;l=await fetch(h,{method:"POST",headers:o,body:r})}if(l.ok){const h=await l.json(),f=(h.text||h.transcript||"").trim();if(f&&f!=="[speech engine unavailable]"){const u=this.cleanIndianEnglish(f);this.options.onTranscriptChange(u),this.handleIncomingSpeech(u,!0,e)}else this.options.onTranscriptChange(""),this.updateState("IDLE")}else console.warn("[LocalWhisper] Transcribe HTTP error:",l.status),this.options.onTranscriptChange(""),this.updateState("IDLE")}catch(s){console.warn("[LocalWhisper] Transcribe error:",s),this.options.onTranscriptChange(""),this.updateState("IDLE")}}pttHold(){this.session.listening||this.setVoiceActive(!0),this.isPttHeld=!0,this.pcmAudioChunks=[],this.options.onTranscriptChange("Listening (PTT held)..."),this.updateState("LISTENING")}pttRelease(){this.isPttHeld&&(this.isPttHeld=!1,this.sendPcmChunksToBackend(!0))}stopLocalWhisper(){if(this.pcmPipeline){try{this.pcmPipeline.stop()}catch{}this.pcmPipeline=null}this.isLocalRecording=!1,this.isSpeakingLocally=!1,this.isPttHeld=!1,this.pcmAudioChunks=[]}destroy(){var e;this.isMounted=!1,this.stopLocalWhisper(),this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null);try{(e=this.recognizer)==null||e.stop()}catch{}}}const dA=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t};function fA({isVoiceActive:t,setIsVoiceActive:e,onVoiceCommand:n,isSpeakingRef:i,lastSpokenTextRef:r,onStateChange:s}){const[a,o]=Q.useState(()=>{try{return localStorage.getItem("friday_voice_mode")==="true"}catch{return!1}}),c=t!==void 0?t:a,l=e||o,[h,f]=Q.useState(""),[u,p]=Q.useState(0),m=Q.useRef(null),y=Q.useRef(n),x=Q.useRef(s);Q.useEffect(()=>{y.current=n,x.current=s});const d=Q.useCallback(P=>{switch(P){case"SPEAKING":return"speaking";case"PROCESSING":return"thinking";case"BARGE_IN":case"LISTENING":return"listening";case"IDLE":default:return"idle"}},[]);Q.useEffect(()=>{const P=new uA({onStateChange:A=>{var G;const L=d(A);(G=x.current)==null||G.call(x,L)},onVoiceCommand:A=>{var L;(L=y.current)==null||L.call(y,A)},onTranscriptChange:A=>{f(A)},onAudioLevel:A=>{p(A)},getApiBase:dA});return P.initSpeechRecognition(),m.current=P,localStorage.getItem("friday_voice_mode")==="true"&&P.setVoiceActive(!0).catch(()=>{}),()=>{P.destroy(),m.current=null}},[d]),Q.useEffect(()=>{const P=r.current;P&&(Rn.registerSpokenText(P),i.current&&Rn.setActiveTtsChunk(P))},[r,i]);const v=Q.useCallback((P,A)=>{var L;(L=m.current)==null||L.onTtsStarted(P,A)},[]),w=Q.useCallback((P,A)=>{var L;(L=m.current)==null||L.onTtsChunkStarted(P,A)},[]),M=Q.useCallback(P=>{var A;(A=m.current)==null||A.onTtsFinished(P)},[]),E=Q.useCallback(P=>{var A;(A=m.current)==null||A.onTtsCancelled(P)},[]),T=Q.useCallback(()=>{var P;(P=m.current)==null||P.onWakeDetected()},[]),C=Q.useCallback(()=>{var P;(P=m.current)==null||P.pttHold()},[]),_=Q.useCallback(()=>{var P;(P=m.current)==null||P.pttRelease()},[]),R=Q.useCallback(async()=>{const P=m.current;if(!P){alert("Speech recognition is not supported in this browser. Please use Chrome or Edge.");return}if(c){l(!1);try{localStorage.setItem("friday_voice_mode","false")}catch{}await P.setVoiceActive(!1),f("")}else{l(!0);try{localStorage.setItem("friday_voice_mode","true")}catch{}await P.setVoiceActive(!0),f("")}},[c,l]);return{isVoiceActive:c,voiceTranscript:h,audioLevel:u,toggleMicrophone:R,pttHold:C,pttRelease:_,onTtsStarted:v,onTtsChunkStarted:w,onTtsFinished:M,onTtsCancelled:E,onWakeDetected:T}}const n0=({timers:t,onCancel:e,onDismiss:n,onAddOneMinute:i,onPause:r,onResume:s})=>{const[a,o]=Q.useState(!1);if(t.length===0)return null;const c=l=>{const h=Math.floor(l/3600),f=Math.floor(l%3600/60),u=l%60;return h>0?`${h.toString().padStart(2,"0")}:${f.toString().padStart(2,"0")}:${u.toString().padStart(2,"0")}`:`${f.toString().padStart(2,"0")}:${u.toString().padStart(2,"0")}`};return g.jsxs("div",{className:"w-full max-w-xl mx-auto mb-2 pointer-events-auto z-30 transition-all duration-300 animate-in fade-in slide-in-from-bottom-3 font-mono",children:[t.length>1&&g.jsxs("div",{className:"flex items-center justify-between px-3 py-1 mb-1 rounded-xl bg-slate-900/80 border border-slate-800 text-[10px] text-slate-400 backdrop-blur-md",children:[g.jsxs("div",{className:"flex items-center gap-1.5 text-cyan-400",children:[g.jsx(uf,{className:"w-3 h-3"}),g.jsxs("span",{className:"font-bold tracking-wider uppercase",children:["Active Timers (",t.length,")"]})]}),g.jsxs("button",{onClick:()=>o(!a),className:"flex items-center gap-1 text-slate-400 hover:text-white transition-colors",children:[g.jsx("span",{children:a?"Expand":"Collapse"}),a?g.jsx(Xs,{className:"w-3 h-3"}):g.jsx(iv,{className:"w-3 h-3"})]})]}),g.jsx("div",{className:`space-y-2 ${a?"hidden":"block"}`,children:t.map(l=>{const h=l.timer_type==="alarm",f=l.is_expired||l.remaining_seconds===0,u=!f&&!!l.is_paused,p=22,m=2*Math.PI*p,y=Math.max(1,l.total_seconds||l.remaining_seconds||60),x=Math.max(0,y-l.remaining_seconds),d=f?1:Math.min(1,Math.max(0,x/y)),v=m*(1-d);return g.jsxs("div",{className:`relative overflow-hidden rounded-2xl border backdrop-blur-xl p-3 sm:p-3.5 transition-all shadow-2xl ${f?"bg-rose-950/80 border-rose-500/80 shadow-rose-500/30 animate-pulse":u?"bg-slate-950/90 border-amber-500/60 shadow-amber-500/20":h?"bg-amber-950/40 border-amber-500/40 shadow-amber-500/20":"bg-slate-950/85 border-cyan-500/40 shadow-cyan-500/20"}`,children:[!f&&g.jsx("div",{className:`absolute bottom-0 left-0 h-1 transition-all duration-1000 ease-linear ${u?"bg-amber-400 opacity-60":"bg-gradient-to-r from-cyan-500 via-blue-500 to-indigo-500 opacity-60"}`,style:{width:`${Math.round(d*100)}%`}}),g.jsxs("div",{className:"flex items-center justify-between gap-3",children:[g.jsxs("div",{className:"relative w-12 h-12 flex-shrink-0 flex items-center justify-center",children:[g.jsxs("svg",{className:"w-12 h-12 -rotate-90 transform",viewBox:"0 0 52 52",children:[g.jsx("circle",{cx:"26",cy:"26",r:p,className:"stroke-slate-800",strokeWidth:"3.5",fill:"transparent"}),g.jsx("circle",{cx:"26",cy:"26",r:p,className:`transition-all duration-1000 ease-linear ${f?"stroke-rose-500":u||h?"stroke-amber-400":"stroke-cyan-400"}`,strokeWidth:"3.5",strokeDasharray:m,strokeDashoffset:v,strokeLinecap:"round",fill:"transparent"})]}),g.jsx("div",{className:"absolute inset-0 flex items-center justify-center pointer-events-none",children:f?g.jsx(Tb,{className:"w-4 h-4 text-rose-300 animate-bounce"}):u?g.jsx(qm,{className:"w-4 h-4 text-amber-300"}):h?g.jsx(Ab,{className:"w-4 h-4 text-amber-300"}):g.jsx(uf,{className:"w-4 h-4 text-cyan-300"})})]}),g.jsxs("div",{className:"flex-1 min-w-0",children:[g.jsxs("div",{className:"flex items-center gap-2 mb-0.5",children:[g.jsx("span",{className:`text-[9px] px-1.5 py-0.2 rounded border font-bold uppercase tracking-wider ${f?"bg-rose-900/80 border-rose-500/60 text-rose-200":u?"bg-amber-950/80 border-amber-500/60 text-amber-300":h?"bg-amber-900/60 border-amber-500/40 text-amber-300":"bg-cyan-950/80 border-cyan-500/40 text-cyan-300"}`,children:f?"TIME'S UP":u?"PAUSED":h?"ALARM":"TIMER"}),!f&&(u?g.jsxs("span",{className:"flex items-center gap-1 text-[10px] text-amber-400 font-sans",children:[g.jsx("span",{className:"w-1.5 h-1.5 rounded-full bg-amber-400"}),g.jsx("span",{children:"Frozen"})]}):g.jsxs("span",{className:"flex items-center gap-1 text-[10px] text-slate-400 font-sans",children:[g.jsx("span",{className:"w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping"}),g.jsx("span",{className:"text-slate-300",children:"Counting"})]}))]}),g.jsxs("div",{className:"flex items-baseline gap-2",children:[g.jsx("span",{className:`text-xl sm:text-2xl font-bold tracking-wider leading-none font-mono ${f?"text-rose-300 font-extrabold animate-pulse":u?"text-amber-200":"text-white"}`,children:f?"00:00":c(l.remaining_seconds)}),g.jsx("span",{className:"text-xs text-slate-300 truncate font-sans",children:l.message})]})]}),g.jsx("div",{className:"flex items-center gap-1.5 flex-shrink-0",children:f?g.jsxs("button",{onClick:()=>n(l.id),className:"px-3 py-1.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold flex items-center gap-1.5 transition-all shadow-lg shadow-rose-950/50 hover:scale-105",children:[g.jsx(sv,{className:"w-3.5 h-3.5"}),g.jsx("span",{children:"Dismiss"})]}):g.jsxs(g.Fragment,{children:[g.jsx("button",{type:"button",onClick:()=>{u?s==null||s(l.id):r==null||r(l.id)},title:u?"Resume timer":"Pause timer",className:`p-1.5 rounded-xl border transition-all hover:scale-105 active:scale-95 ${u?"bg-amber-500/20 text-amber-300 border-amber-500/50 hover:bg-amber-500/30":"text-slate-300 hover:text-cyan-300 glass-panel border-slate-700/80 hover:border-cyan-500/50"}`,children:u?g.jsx(lv,{className:"w-3.5 h-3.5 fill-current"}):g.jsx(qm,{className:"w-3.5 h-3.5"})}),g.jsxs("button",{type:"button",onClick:()=>i(l.id),title:"Add 1 minute",className:"px-2 py-1 rounded-xl glass-panel border border-slate-700/80 hover:border-cyan-500/50 text-slate-300 hover:text-cyan-300 text-[11px] font-bold flex items-center gap-0.5 transition-all hover:scale-105 active:scale-95",children:[g.jsx(Kl,{className:"w-3 h-3 text-cyan-400"}),g.jsx("span",{children:"1m"})]}),g.jsx("button",{type:"button",onClick:()=>e(l.id),title:"Cancel timer",className:"p-1.5 rounded-xl text-slate-400 hover:text-rose-300 hover:bg-rose-950/40 border border-transparent hover:border-rose-500/30 transition-all hover:scale-105 active:scale-95",children:g.jsx(jr,{className:"w-4 h-4"})})]})})]})]},l.id)})})]})},hA=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},i0=()=>{try{const t=window.AudioContext||window.webkitAudioContext;if(!t)return;const e=new t,n=e.currentTime,i=e.createOscillator(),r=e.createGain();i.type="sine",i.frequency.setValueAtTime(1046.5,n),i.frequency.exponentialRampToValueAtTime(1318.5,n+.15),r.gain.setValueAtTime(.25,n),r.gain.exponentialRampToValueAtTime(.001,n+.35),i.connect(r),r.connect(e.destination),i.start(n),i.stop(n+.35);const s=e.createOscillator(),a=e.createGain();s.type="sine",s.frequency.setValueAtTime(1567.98,n+.18),s.frequency.exponentialRampToValueAtTime(2093,n+.35),a.gain.setValueAtTime(.25,n+.18),a.gain.exponentialRampToValueAtTime(.001,n+.7),s.connect(a),a.connect(e.destination),s.start(n+.18),s.stop(n+.7)}catch{}};function pA(){const[t,e]=Q.useState([]),n=Q.useRef(new Set),i=Q.useCallback(async()=>{try{const l=hA(),f=await(await fetch(`${l}/api/timers`)).json();if(f.success&&Array.isArray(f.timers)){const u=Date.now(),p=f.timers.map(m=>{const y=m.run_at?new Date(m.run_at).getTime():u,x=m.is_paused&&typeof m.remaining_seconds=="number"?m.remaining_seconds:Math.max(0,Math.round((y-u)/1e3));return{id:m.id,message:m.message||"Timer",total_seconds:m.total_seconds||x||60,remaining_seconds:x,run_at:m.run_at||new Date(u+x*1e3).toISOString(),created_at:m.created_at,timer_type:m.timer_type||"timer",is_expired:x===0,is_paused:!!m.is_paused}});e(p)}}catch(l){console.error("[useActiveTimers] Failed to load timers:",l)}},[]);Q.useEffect(()=>{i()},[i]),Q.useEffect(()=>{const l=h=>{const f=h.detail;if(!f)return;const{type:u,data:p}=f;if(u==="timer_created"){const m=Date.now(),y=p.run_at?new Date(p.run_at).getTime():m+(p.total_seconds||60)*1e3,x=Math.max(0,Math.round((y-m)/1e3)),d={id:p.id,message:p.message||"Timer",total_seconds:p.total_seconds||x||60,remaining_seconds:x,run_at:p.run_at||new Date(y).toISOString(),created_at:p.created_at,timer_type:p.timer_type||"timer",is_expired:!1,is_paused:!1};e(v=>[...v.filter(M=>M.id!==d.id),d])}else if(u==="timer_paused")p.id&&e(m=>m.map(y=>y.id===p.id?{...y,is_paused:!0,remaining_seconds:typeof p.remaining_seconds=="number"?p.remaining_seconds:y.remaining_seconds}:y));else if(u==="timer_resumed")p.id&&e(m=>m.map(y=>y.id===p.id?{...y,is_paused:!1,remaining_seconds:typeof p.remaining_seconds=="number"?p.remaining_seconds:y.remaining_seconds,run_at:p.run_at||new Date(Date.now()+(p.remaining_seconds||y.remaining_seconds)*1e3).toISOString()}:y));else if(u==="timer_cancelled")p.id?(e(m=>m.filter(y=>y.id!==p.id)),n.current.delete(p.id)):p.target==="all"&&(e([]),n.current.clear());else if(u==="timer_expired"||u==="reminder_alert"){const m=p.id;m&&!n.current.has(m)&&(n.current.add(m),i0()),e(y=>y.map(x=>x.id===m||p.message&&x.message===p.message?{...x,remaining_seconds:0,is_expired:!0,is_paused:!1}:x))}};return window.addEventListener("friday_timer_event",l),()=>{window.removeEventListener("friday_timer_event",l)}},[]),Q.useEffect(()=>{if(t.length===0)return;const l=setInterval(()=>{const h=Date.now();e(f=>f.map(u=>{if(u.is_expired||u.is_paused)return u;const p=new Date(u.run_at).getTime(),m=Math.max(0,Math.round((p-h)/1e3));return m===0&&!u.is_expired?(n.current.has(u.id)||(n.current.add(u.id),i0()),{...u,remaining_seconds:0,is_expired:!0}):m!==u.remaining_seconds?{...u,remaining_seconds:m}:u}))},1e3);return()=>clearInterval(l)},[t.length]);const r=Q.useCallback(async l=>{e(h=>h.filter(f=>f.id!==l)),n.current.delete(l);try{await vl(`/api/timers/${l}`)}catch(h){console.error("[useActiveTimers] Failed to delete timer on backend:",h)}},[]),s=Q.useCallback(async l=>{e(h=>h.map(f=>f.id===l?{...f,is_paused:!0}:f));try{await Qn("/api/timers/pause",{job_id:l})}catch(h){console.error("[useActiveTimers] Failed to pause timer on backend:",h)}},[]),a=Q.useCallback(async l=>{e(h=>h.map(f=>{if(f.id===l){const u=new Date(Date.now()+f.remaining_seconds*1e3).toISOString();return{...f,is_paused:!1,run_at:u}}return f}));try{await Qn("/api/timers/resume",{job_id:l})}catch(h){console.error("[useActiveTimers] Failed to resume timer on backend:",h)}},[]),o=Q.useCallback(l=>{e(h=>h.filter(f=>f.id!==l)),n.current.delete(l),vl(`/api/timers/${l}`).catch(()=>{})},[]),c=Q.useCallback(async l=>{const h=t.find(m=>m.id===l);if(!h)return;const f=h.remaining_seconds+60,u=h.total_seconds+60,p=new Date(Date.now()+f*1e3).toISOString();e(m=>m.map(y=>y.id===l?{...y,remaining_seconds:f,total_seconds:u,run_at:p,is_expired:!1}:y)),n.current.delete(l);try{await vl(`/api/timers/${l}`),await Qn("/api/timers",{message:h.message,seconds:f})}catch(m){console.error("[useActiveTimers] Failed to extend timer:",m)}},[t]);return{timers:t,cancelTimer:r,pauseTimer:s,resumeTimer:a,dismissTimer:o,addOneMinute:c,fetchActiveTimers:i}}const mA=()=>{var D;const t=typeof window<"u"&&!!((D=window.electronAPI)!=null&&D.setUiMode),[e,n]=Q.useState(t?"capsule":"hud"),[i,r]=Q.useState(!1),[s,a]=Q.useState(""),[o,c]=Q.useState({cpu:0,mem:0,battery:100}),[l,h]=Q.useState(null),[f,u]=Q.useState(null);Q.useEffect(()=>{ki()},[]);const{currentModel:p,currentVoice:m,availableModels:y,setCurrentModel:x,setCurrentVoice:d,selectModel:v,selectVoice:w,refreshModels:M}=nA(),E=Q.useCallback((ue,de)=>{x(ue),localStorage.setItem("friday_selected_model",ue),de&&localStorage.setItem("friday_selected_provider",de)},[x]),T=Q.useCallback(ue=>{d(ue),localStorage.setItem("friday_selected_voice",ue)},[d]),[C,_]=Q.useState(()=>{try{return localStorage.getItem("friday_voice_mode")==="true"}catch{return!1}}),R=p0.useRef({}),{state:P,setState:A,messages:L,setMessages:G,isWsConnected:j,isSpeakingRef:k,lastSpokenTextRef:K,ttsCooldownTimerRef:B}=iA({isVoiceActive:C,onModelSwitched:E,onVoiceSwitched:T,onTtsStarted:(ue,de)=>{var N,S;return(S=(N=R.current).onTtsStarted)==null?void 0:S.call(N,ue,de)},onTtsChunkStarted:(ue,de)=>{var N,S;return(S=(N=R.current).onTtsChunkStarted)==null?void 0:S.call(N,ue,de)},onTtsFinished:ue=>{var de,N;return(N=(de=R.current).onTtsFinished)==null?void 0:N.call(de,ue)},onTtsCancelled:ue=>{var de,N;return(N=(de=R.current).onTtsCancelled)==null?void 0:N.call(de,ue)},onWakeDetected:()=>{var ue,de;return(de=(ue=R.current).onWakeDetected)==null?void 0:de.call(ue)}}),{timers:U,cancelTimer:X,pauseTimer:ee,resumeTimer:ie,dismissTimer:oe,addOneMinute:Ve}=pA(),Oe=Q.useCallback(async(ue,de=!1)=>{df();const N=`user-${Date.now()}`,S=new Date().toLocaleTimeString();G(F=>[...F,{id:N,role:"user",text:ue,timestamp:S}]),A("thinking");try{const V=await Qn(de?"/api/voice/process":"/api/command",{command:ue,text:ue,speak:!0});if(!V.ok)throw new Error(`Request failed (${V.status})`);const Y=await V.json();if(Y.action==="ignored_no_wake_word"){G(fe=>fe.filter(J=>J.id!==N)),A("idle");return}if(Y.requires_confirmation&&Y.pending_confirmation){h({tool:Y.pending_confirmation.tool,arguments:Y.pending_confirmation.arguments,prompt:Y.pending_confirmation.prompt||Y.response||"Please confirm this action."}),A("idle"),k.current=!1;return}const ce=Y.response||Y.text||"";if(ce){if(A("speaking"),k.current=!0,K.current=ce.toLowerCase().trim(),Rn.registerSpokenText(ce),G(fe=>fe.length>0&&fe[fe.length-1].role==="assistant"&&fe[fe.length-1].text===ce?fe:[...fe,{id:`asst-${Date.now()}`,role:"assistant",text:ce,timestamp:new Date().toLocaleTimeString()}]),!j){clearTimeout(B.current);const fe=Math.min(9e4,Math.max(8e3,ce.split(" ").length*600+4e3));B.current=setTimeout(()=>{k.current=!1,A("idle")},fe)}}else k.current=!1,A("idle")}catch(F){k.current=!1,A("idle"),u(F instanceof Error?F.message:"Command failed. Is the FRIDAY backend running?"),console.error("Command dispatch error:",F)}},[A,G,k,K,B,j]),He=Q.useCallback(()=>{df(),k.current=!1,A(C?"listening":"idle")},[A,k,C]),Z=Q.useCallback(async()=>{const ue=l;if(h(null),!!ue){A("thinking");try{const N=await(await Qn("/api/command/confirm",{tool:ue.tool,arguments:ue.arguments||{}})).json(),S=N.response||(N.success?"Done.":"Action failed.");G(F=>[...F,{id:`asst-${Date.now()}`,role:"assistant",text:S,timestamp:new Date().toLocaleTimeString()}]),N.success||u(S)}catch(de){u(de instanceof Error?de.message:"Confirmation failed.")}finally{A(C?"listening":"idle")}}},[l,A,G,C]),ae=Q.useCallback(()=>{h(null),G(ue=>[...ue,{id:`asst-${Date.now()}`,role:"assistant",text:"Okay, cancelled.",timestamp:new Date().toLocaleTimeString()}])},[G]),se=Q.useCallback(ue=>{let de=ue.trim();const N=de.toLowerCase();if(N.startsWith("hey friday")?de=de.substring(10).replace(/^[,\s]+/,"").trim():N.startsWith("hi friday")?de=de.substring(9).replace(/^[,\s]+/,"").trim():N.startsWith("friday")&&(de=de.substring(6).replace(/^[,\s]+/,"").trim()),l){const S=(de||ue).toLowerCase().replace(/[.,!?]+/g,"").trim();if(["yes","confirm","proceed","do it","go ahead","ok","okay","sure","yeah","yup"].includes(S)){Z();return}if(["no","cancel","abort","nope","dont","don't","never mind","nevermind"].includes(S)){ae();return}}Oe(de||ue,!0)},[Oe,l,Z,ae]),he=Q.useCallback(ue=>{A(ue)},[A]),Te=Q.useCallback(ue=>{Oe(`click the "${ue}" button`,!1)},[Oe]),{voiceTranscript:_e,audioLevel:Qe,toggleMicrophone:Ue,pttHold:qe,pttRelease:q,onTtsStarted:pe,onTtsChunkStarted:ke,onTtsFinished:je,onTtsCancelled:$e,onWakeDetected:be}=fA({isVoiceActive:C,setIsVoiceActive:_,onVoiceCommand:se,isSpeakingRef:k,lastSpokenTextRef:K,onStateChange:he});Q.useEffect(()=>{if(typeof window>"u")return;document.body.classList.toggle("capsule-shell",t&&e!=="hud");const ue=window.electronAPI;ue!=null&&ue.setUiMode&&ue.setUiMode(e)},[e,t]),Q.useEffect(()=>{l&&e==="capsule"&&n("popup")},[l,e]),Q.useEffect(()=>{var ue;if(typeof window<"u"&&window.electronAPI){const de=window.electronAPI;de.toggleVoiceMode(()=>{Ue()}),(ue=de.onTogglePopup)==null||ue.call(de,()=>{n(N=>N==="capsule"?"popup":"capsule")})}},[Ue]),Q.useEffect(()=>{R.current={onTtsStarted:pe,onTtsChunkStarted:ke,onTtsFinished:je,onTtsCancelled:$e,onWakeDetected:be}},[pe,ke,je,$e,be]),Q.useEffect(()=>{let ue=!0;const de=mr(),N=()=>{fetch(`${de}/api/telemetry`).then(F=>F.json()).then(F=>{var V;ue&&F.telemetry&&c({cpu:Math.round(F.telemetry.cpu_percent||0),mem:Math.round(F.telemetry.memory_percent||0),battery:Math.round(((V=F.telemetry.battery)==null?void 0:V.percent)||100)})}).catch(()=>{})};N();const S=setInterval(N,5e3);return()=>{ue=!1,clearInterval(S)}},[]);const at=ue=>{ue.preventDefault(),s.trim()&&(Oe(s.trim(),!1),a(""))},ze=async ue=>{ue==="crawl"?await Oe("Crawl and summarize top 5 tech articles from https://news.ycombinator.com"):ue==="weather"?await Oe("What is the current weather forecast?"):ue==="health"?await Oe("Run system diagnostics and report CPU, memory, and disk health."):ue==="downloads"?await Oe("List the latest 5 downloaded files in my Downloads directory."):ue==="timer"&&await Oe("Set a 1 minute timer for quick focus.")};if(e!=="hud"){const ue=L.slice(-16);return g.jsxs("div",{className:"w-screen h-screen flex flex-col items-center justify-end p-2 bg-transparent select-none overflow-hidden font-sans",children:[e==="popup"&&g.jsxs("div",{className:"friday-glass-popup w-[424px] flex-1 min-h-0 mb-2.5 rounded-2xl border border-cyan-400/25 flex flex-col overflow-hidden",children:[g.jsxs("div",{className:"app-drag flex items-center justify-between px-3.5 py-2.5 border-b border-slate-800/80 bg-slate-900/50",children:[g.jsxs("div",{className:"flex items-center gap-2",children:[g.jsx("span",{className:"text-xs font-mono font-bold tracking-wider text-cyan-400",children:"FRIDAY"}),g.jsxs("span",{className:"text-[10px] font-mono text-slate-400",children:["CPU ",o.cpu,"% · RAM ",o.mem,"%"]})]}),g.jsxs("div",{className:"app-no-drag flex items-center gap-1.5",children:[g.jsx(ff,{currentModel:p,availableModels:y,onSelectModel:v,onRefreshModels:M}),g.jsx("button",{type:"button",onClick:()=>n("capsule"),title:"Collapse to Capsule",className:"p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/80 transition-colors",children:g.jsx($m,{className:"w-3.5 h-3.5"})})]})]}),g.jsxs("div",{className:"flex items-center gap-1.5 px-3.5 py-1.5 border-b border-slate-800/60 bg-slate-900/25 overflow-x-auto",children:[g.jsx("span",{className:"text-[10px] font-mono text-slate-500 shrink-0",children:"Presets:"}),["coding","research","focus"].map(de=>g.jsx("button",{type:"button",onClick:()=>Oe(`arrange workspace ${de}`,!1),className:"px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/40 transition-colors capitalize shrink-0",children:de},de)),g.jsx("button",{type:"button",onClick:()=>Oe("list my projects",!1),className:"px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-cyan-400/90 hover:text-cyan-300 hover:border-cyan-500/40 transition-colors shrink-0",children:"D:\\Projects"})]}),U.length>0&&g.jsx("div",{className:"px-3 pt-2",children:g.jsx(n0,{timers:U,onCancel:X,onPause:ee,onResume:ie,onDismiss:oe,onAddOneMinute:Ve})}),g.jsx("div",{className:"flex-1 min-h-0 overflow-y-auto px-3.5 py-3 space-y-2.5",children:ue.map(de=>g.jsx("div",{className:`flex flex-col ${de.role==="user"?"items-end":"items-start"}`,children:g.jsx("div",{className:`max-w-[88%] px-3 py-2 rounded-xl text-xs leading-relaxed whitespace-pre-wrap break-words ${de.role==="user"?"bg-cyan-500/15 border border-cyan-500/30 text-cyan-50":"bg-slate-900/90 border border-slate-800 text-slate-200"}`,children:de.text})},de.id))}),g.jsxs("form",{onSubmit:at,className:"flex items-center gap-2 px-3 py-2.5 border-t border-slate-800/80 bg-slate-900/40",children:[g.jsx("input",{type:"text",value:s,onChange:de=>a(de.target.value),placeholder:"Ask FRIDAY...",className:"flex-1 bg-slate-900/90 border border-slate-800 focus:border-cyan-500/60 rounded-xl px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"}),g.jsx("button",{type:"submit",disabled:!s.trim(),className:"p-2 rounded-xl bg-cyan-500/20 border border-cyan-500/40 text-cyan-300 hover:bg-cyan-500/30 disabled:opacity-40 transition-colors",title:"Send",children:g.jsx(cv,{className:"w-3.5 h-3.5"})})]})]}),g.jsx($b,{state:P,isVoiceActive:C,audioLevel:Qe,transcript:_e,isPopupOpen:e==="popup",onToggleMic:Ue,onPttHold:qe,onPttRelease:q,onStop:He,onTogglePopup:()=>n(de=>de==="capsule"?"popup":"capsule"),onOpenHud:()=>n("hud")}),g.jsx(Qm,{pending:l,onConfirm:Z,onCancel:ae}),g.jsx(Jm,{message:f,onDismiss:()=>u(null)}),g.jsx(e0,{onAutopilotClick:Te})]})}return g.jsxs("div",{className:"min-h-screen w-full flex flex-col items-center justify-between p-4 sm:p-6 bg-slate-950/95 relative select-none overflow-hidden font-sans",children:[g.jsx(Sb,{state:P,onClick:()=>r(!i)}),g.jsxs("div",{className:"fixed top-4 left-4 right-4 flex items-center justify-between z-30 pointer-events-auto",children:[g.jsxs("div",{className:"flex items-center gap-2.5",children:[g.jsxs("div",{className:"flex items-center gap-2 px-3.5 py-1.5 rounded-full glass-panel border border-cyan-500/30 text-[11px] font-mono shadow-2xl backdrop-blur-md",children:[g.jsx("span",{className:`w-2 h-2 rounded-full ${j?"bg-cyan-400 animate-pulse glow-cyan":"bg-rose-500"}`}),g.jsx("span",{className:"text-slate-200 font-bold tracking-wider",children:j?"FRIDAY // v2.1":"DISCONNECTED"})]}),g.jsxs("button",{onClick:Ue,className:`flex items-center gap-2 px-3.5 py-1.5 rounded-full border text-[11px] font-mono transition-all shadow-2xl backdrop-blur-md ${C?"bg-rose-950/80 border-rose-500 text-rose-300 shadow-rose-500/30 animate-pulse":"glass-panel border-slate-800 text-slate-400 hover:text-white hover:border-slate-700"}`,children:[C?g.jsx(Yl,{className:"w-3.5 h-3.5 text-rose-400"}):g.jsx(ov,{className:"w-3.5 h-3.5"}),g.jsx("span",{children:C?'VOICE LISTENING ("Friday")':"MIC OFF"})]}),g.jsxs("div",{className:"hidden lg:flex items-center gap-3 px-3.5 py-1.5 rounded-full glass-panel border border-slate-800 text-[11px] font-mono text-slate-400 backdrop-blur-md",children:[g.jsxs("div",{className:"flex items-center gap-1",children:[g.jsx(Mh,{className:"w-3 h-3 text-cyan-400"}),g.jsxs("span",{children:["CPU: ",g.jsxs("strong",{className:"text-slate-200",children:[o.cpu,"%"]})]})]}),g.jsxs("div",{className:"flex items-center gap-1",children:[g.jsx(nv,{className:"w-3 h-3 text-emerald-400"}),g.jsxs("span",{children:["RAM: ",g.jsxs("strong",{className:"text-slate-200",children:[o.mem,"%"]})]})]})]})]}),g.jsxs("div",{className:"flex items-center gap-2",children:[t&&g.jsxs("button",{type:"button",onClick:()=>n("capsule"),title:"Collapse to Floating Capsule",className:"flex items-center gap-1.5 px-3 py-1.5 rounded-full glass-panel border border-cyan-500/30 text-[11px] font-mono text-cyan-300 hover:bg-cyan-500/15 transition-colors",children:[g.jsx($m,{className:"w-3.5 h-3.5"}),g.jsx("span",{children:"Capsule"})]}),g.jsx(ff,{currentModel:p,availableModels:y,onSelectModel:v,onRefreshModels:M})]})]}),g.jsx("div",{className:"flex-1 flex flex-col items-center justify-center z-10 pointer-events-none mt-12 max-w-xl w-full px-4",children:_e&&C&&g.jsxs("div",{className:"mb-4 px-6 py-3 rounded-2xl glass-panel-glow border border-cyan-400/40 text-xs font-mono text-cyan-200 max-w-lg text-center shadow-2xl backdrop-blur-xl animate-in fade-in zoom-in duration-200 flex items-center gap-2",children:[g.jsx("span",{className:"w-2 h-2 rounded-full bg-cyan-400 animate-ping"}),g.jsxs("span",{className:"italic",children:['"',_e,'"']})]})}),g.jsxs("div",{className:"flex flex-col items-center z-20 pointer-events-auto pb-3 gap-3 w-full max-w-3xl px-4",children:[g.jsx(n0,{timers:U,onCancel:X,onPause:ee,onResume:ie,onDismiss:oe,onAddOneMinute:Ve}),g.jsxs("form",{onSubmit:at,className:"w-full flex items-center gap-2 p-1.5 pl-4 rounded-2xl glass-panel-glow border border-cyan-500/30 shadow-2xl backdrop-blur-2xl transition-all focus-within:border-cyan-400 focus-within:shadow-cyan-500/20",children:[g.jsx("input",{type:"text",value:s,onChange:ue=>a(ue.target.value),placeholder:'Ask Friday, execute command, or say "Friday"...',className:"flex-1 bg-transparent border-none text-xs sm:text-sm text-slate-100 placeholder-slate-500 focus:outline-none font-sans"}),g.jsx("button",{type:"button",onClick:Ue,onMouseDown:()=>qe(),onMouseUp:()=>q(),onTouchStart:()=>qe(),onTouchEnd:()=>q(),title:C?"Mute Voice (or hold to Push-to-Talk)":"Activate Voice Mode (or hold to Push-to-Talk)",className:`p-2 rounded-xl border transition-all ${C?"bg-rose-500/20 border-rose-500 text-rose-400 animate-pulse":"bg-slate-900 border-slate-800 text-slate-400 hover:text-white"}`,children:g.jsx(Yl,{className:"w-4 h-4"})}),g.jsx("button",{type:"submit",disabled:!s.trim(),className:"px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-mono text-xs font-bold transition-all shadow-lg shadow-cyan-500/25 hover:scale-105 active:scale-95 disabled:opacity-40 disabled:pointer-events-none",children:"SEND"}),(P==="thinking"||P==="speaking")&&g.jsxs("button",{type:"button",onClick:He,title:"Stop / Cancel","aria-label":"Stop or cancel the current action",className:"flex items-center gap-1.5 px-3 py-2 rounded-xl bg-rose-500/90 hover:bg-rose-400 text-white font-mono text-xs font-bold transition-all shadow-lg shadow-rose-500/25 active:scale-95",children:[g.jsx(uv,{className:"w-3.5 h-3.5"}),"STOP"]})]}),g.jsx(tA,{onAction:ze}),g.jsxs("button",{onClick:()=>r(!i),className:"flex items-center gap-2 px-5 py-1.5 rounded-xl glass-panel border border-cyan-500/20 text-[11px] font-mono text-cyan-300 hover:bg-slate-900/90 transition-all hover:scale-105 shadow-2xl backdrop-blur-md",children:[g.jsx(Ub,{className:"w-3.5 h-3.5"}),g.jsx("span",{children:i?"Close Telemetry":`Telemetry & Workspace (${L.length})`})]})]}),g.jsx(eA,{isOpen:i,onClose:()=>r(!1),messages:L,onSendMessage:ue=>Oe(ue,!1),isListening:C,onToggleMic:Ue,currentModel:p,onModelChange:v,currentVoice:m,onVoiceChange:w,availableModels:y}),g.jsx(Qm,{pending:l,onConfirm:Z,onCancel:ae}),g.jsx(Jm,{message:f,onDismiss:()=>u(null)}),g.jsx(e0,{onAutopilotClick:Te})]})};Tu.createRoot(document.getElementById("root")).render(g.jsx(p0.StrictMode,{children:g.jsx(mA,{})}));
