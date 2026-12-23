var wv=Object.defineProperty;var Ev=(t,e,n)=>e in t?wv(t,e,{enumerable:!0,configurable:!0,writable:!0,value:n}):t[e]=n;var vt=(t,e,n)=>Ev(t,typeof e!="symbol"?e+"":e,n);(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))i(r);new MutationObserver(r=>{for(const s of r)if(s.type==="childList")for(const a of s.addedNodes)a.tagName==="LINK"&&a.rel==="modulepreload"&&i(a)}).observe(document,{childList:!0,subtree:!0});function n(r){const s={};return r.integrity&&(s.integrity=r.integrity),r.referrerPolicy&&(s.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?s.credentials="include":r.crossOrigin==="anonymous"?s.credentials="omit":s.credentials="same-origin",s}function i(r){if(r.ep)return;r.ep=!0;const s=n(r);fetch(r.href,s)}})();function bv(t){return t&&t.__esModule&&Object.prototype.hasOwnProperty.call(t,"default")?t.default:t}var d0={exports:{}},Jl={},f0={exports:{}},tt={};/**
 * @license React
 * react.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var no=Symbol.for("react.element"),Tv=Symbol.for("react.portal"),Av=Symbol.for("react.fragment"),Cv=Symbol.for("react.strict_mode"),Rv=Symbol.for("react.profiler"),Nv=Symbol.for("react.provider"),Pv=Symbol.for("react.context"),Lv=Symbol.for("react.forward_ref"),Dv=Symbol.for("react.suspense"),Iv=Symbol.for("react.memo"),Uv=Symbol.for("react.lazy"),Gh=Symbol.iterator;function kv(t){return t===null||typeof t!="object"?null:(t=Gh&&t[Gh]||t["@@iterator"],typeof t=="function"?t:null)}var h0={isMounted:function(){return!1},enqueueForceUpdate:function(){},enqueueReplaceState:function(){},enqueueSetState:function(){}},p0=Object.assign,m0={};function qs(t,e,n){this.props=t,this.context=e,this.refs=m0,this.updater=n||h0}qs.prototype.isReactComponent={};qs.prototype.setState=function(t,e){if(typeof t!="object"&&typeof t!="function"&&t!=null)throw Error("setState(...): takes an object of state variables to update or a function which returns an object of state variables.");this.updater.enqueueSetState(this,t,e,"setState")};qs.prototype.forceUpdate=function(t){this.updater.enqueueForceUpdate(this,t,"forceUpdate")};function g0(){}g0.prototype=qs.prototype;function mf(t,e,n){this.props=t,this.context=e,this.refs=m0,this.updater=n||h0}var gf=mf.prototype=new g0;gf.constructor=mf;p0(gf,qs.prototype);gf.isPureReactComponent=!0;var Wh=Array.isArray,x0=Object.prototype.hasOwnProperty,xf={current:null},v0={key:!0,ref:!0,__self:!0,__source:!0};function _0(t,e,n){var i,r={},s=null,a=null;if(e!=null)for(i in e.ref!==void 0&&(a=e.ref),e.key!==void 0&&(s=""+e.key),e)x0.call(e,i)&&!v0.hasOwnProperty(i)&&(r[i]=e[i]);var o=arguments.length-2;if(o===1)r.children=n;else if(1<o){for(var l=Array(o),c=0;c<o;c++)l[c]=arguments[c+2];r.children=l}if(t&&t.defaultProps)for(i in o=t.defaultProps,o)r[i]===void 0&&(r[i]=o[i]);return{$$typeof:no,type:t,key:s,ref:a,props:r,_owner:xf.current}}function Fv(t,e){return{$$typeof:no,type:t.type,key:e,ref:t.ref,props:t.props,_owner:t._owner}}function vf(t){return typeof t=="object"&&t!==null&&t.$$typeof===no}function Ov(t){var e={"=":"=0",":":"=2"};return"$"+t.replace(/[=:]/g,function(n){return e[n]})}var jh=/\/+/g;function Mc(t,e){return typeof t=="object"&&t!==null&&t.key!=null?Ov(""+t.key):e.toString(36)}function nl(t,e,n,i,r){var s=typeof t;(s==="undefined"||s==="boolean")&&(t=null);var a=!1;if(t===null)a=!0;else switch(s){case"string":case"number":a=!0;break;case"object":switch(t.$$typeof){case no:case Tv:a=!0}}if(a)return a=t,r=r(a),t=i===""?"."+Mc(a,0):i,Wh(r)?(n="",t!=null&&(n=t.replace(jh,"$&/")+"/"),nl(r,e,n,"",function(c){return c})):r!=null&&(vf(r)&&(r=Fv(r,n+(!r.key||a&&a.key===r.key?"":(""+r.key).replace(jh,"$&/")+"/")+t)),e.push(r)),1;if(a=0,i=i===""?".":i+":",Wh(t))for(var o=0;o<t.length;o++){s=t[o];var l=i+Mc(s,o);a+=nl(s,e,n,l,r)}else if(l=kv(t),typeof l=="function")for(t=l.call(t),o=0;!(s=t.next()).done;)s=s.value,l=i+Mc(s,o++),a+=nl(s,e,n,l,r);else if(s==="object")throw e=String(t),Error("Objects are not valid as a React child (found: "+(e==="[object Object]"?"object with keys {"+Object.keys(t).join(", ")+"}":e)+"). If you meant to render a collection of children, use an array instead.");return a}function ho(t,e,n){if(t==null)return t;var i=[],r=0;return nl(t,i,"","",function(s){return e.call(n,s,r++)}),i}function Bv(t){if(t._status===-1){var e=t._result;e=e(),e.then(function(n){(t._status===0||t._status===-1)&&(t._status=1,t._result=n)},function(n){(t._status===0||t._status===-1)&&(t._status=2,t._result=n)}),t._status===-1&&(t._status=0,t._result=e)}if(t._status===1)return t._result.default;throw t._result}var cn={current:null},il={transition:null},zv={ReactCurrentDispatcher:cn,ReactCurrentBatchConfig:il,ReactCurrentOwner:xf};function y0(){throw Error("act(...) is not supported in production builds of React.")}tt.Children={map:ho,forEach:function(t,e,n){ho(t,function(){e.apply(this,arguments)},n)},count:function(t){var e=0;return ho(t,function(){e++}),e},toArray:function(t){return ho(t,function(e){return e})||[]},only:function(t){if(!vf(t))throw Error("React.Children.only expected to receive a single React element child.");return t}};tt.Component=qs;tt.Fragment=Av;tt.Profiler=Rv;tt.PureComponent=mf;tt.StrictMode=Cv;tt.Suspense=Dv;tt.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED=zv;tt.act=y0;tt.cloneElement=function(t,e,n){if(t==null)throw Error("React.cloneElement(...): The argument must be a React element, but you passed "+t+".");var i=p0({},t.props),r=t.key,s=t.ref,a=t._owner;if(e!=null){if(e.ref!==void 0&&(s=e.ref,a=xf.current),e.key!==void 0&&(r=""+e.key),t.type&&t.type.defaultProps)var o=t.type.defaultProps;for(l in e)x0.call(e,l)&&!v0.hasOwnProperty(l)&&(i[l]=e[l]===void 0&&o!==void 0?o[l]:e[l])}var l=arguments.length-2;if(l===1)i.children=n;else if(1<l){o=Array(l);for(var c=0;c<l;c++)o[c]=arguments[c+2];i.children=o}return{$$typeof:no,type:t.type,key:r,ref:s,props:i,_owner:a}};tt.createContext=function(t){return t={$$typeof:Pv,_currentValue:t,_currentValue2:t,_threadCount:0,Provider:null,Consumer:null,_defaultValue:null,_globalName:null},t.Provider={$$typeof:Nv,_context:t},t.Consumer=t};tt.createElement=_0;tt.createFactory=function(t){var e=_0.bind(null,t);return e.type=t,e};tt.createRef=function(){return{current:null}};tt.forwardRef=function(t){return{$$typeof:Lv,render:t}};tt.isValidElement=vf;tt.lazy=function(t){return{$$typeof:Uv,_payload:{_status:-1,_result:t},_init:Bv}};tt.memo=function(t,e){return{$$typeof:Iv,type:t,compare:e===void 0?null:e}};tt.startTransition=function(t){var e=il.transition;il.transition={};try{t()}finally{il.transition=e}};tt.unstable_act=y0;tt.useCallback=function(t,e){return cn.current.useCallback(t,e)};tt.useContext=function(t){return cn.current.useContext(t)};tt.useDebugValue=function(){};tt.useDeferredValue=function(t){return cn.current.useDeferredValue(t)};tt.useEffect=function(t,e){return cn.current.useEffect(t,e)};tt.useId=function(){return cn.current.useId()};tt.useImperativeHandle=function(t,e,n){return cn.current.useImperativeHandle(t,e,n)};tt.useInsertionEffect=function(t,e){return cn.current.useInsertionEffect(t,e)};tt.useLayoutEffect=function(t,e){return cn.current.useLayoutEffect(t,e)};tt.useMemo=function(t,e){return cn.current.useMemo(t,e)};tt.useReducer=function(t,e,n){return cn.current.useReducer(t,e,n)};tt.useRef=function(t){return cn.current.useRef(t)};tt.useState=function(t){return cn.current.useState(t)};tt.useSyncExternalStore=function(t,e,n){return cn.current.useSyncExternalStore(t,e,n)};tt.useTransition=function(){return cn.current.useTransition()};tt.version="18.3.1";f0.exports=tt;var j=f0.exports;const Tu=bv(j);/**
 * @license React
 * react-jsx-runtime.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var Vv=j,Hv=Symbol.for("react.element"),Gv=Symbol.for("react.fragment"),Wv=Object.prototype.hasOwnProperty,jv=Vv.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED.ReactCurrentOwner,Xv={key:!0,ref:!0,__self:!0,__source:!0};function S0(t,e,n){var i,r={},s=null,a=null;n!==void 0&&(s=""+n),e.key!==void 0&&(s=""+e.key),e.ref!==void 0&&(a=e.ref);for(i in e)Wv.call(e,i)&&!Xv.hasOwnProperty(i)&&(r[i]=e[i]);if(t&&t.defaultProps)for(i in e=t.defaultProps,e)r[i]===void 0&&(r[i]=e[i]);return{$$typeof:Hv,type:t,key:s,ref:a,props:r,_owner:jv.current}}Jl.Fragment=Gv;Jl.jsx=S0;Jl.jsxs=S0;d0.exports=Jl;var m=d0.exports,Au={},M0={exports:{}},Cn={},w0={exports:{}},E0={};/**
 * @license React
 * scheduler.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */(function(t){function e(U,q){var ne=U.length;U.push(q);e:for(;0<ne;){var ce=ne-1>>>1,ue=U[ce];if(0<r(ue,q))U[ce]=q,U[ne]=ue,ne=ce;else break e}}function n(U){return U.length===0?null:U[0]}function i(U){if(U.length===0)return null;var q=U[0],ne=U.pop();if(ne!==q){U[0]=ne;e:for(var ce=0,ue=U.length,Le=ue>>>1;ce<Le;){var Ye=2*(ce+1)-1,Be=U[Ye],Q=Ye+1,se=U[Q];if(0>r(Be,ne))Q<ue&&0>r(se,Be)?(U[ce]=se,U[Q]=ne,ce=Q):(U[ce]=Be,U[Ye]=ne,ce=Ye);else if(Q<ue&&0>r(se,ne))U[ce]=se,U[Q]=ne,ce=Q;else break e}}return q}function r(U,q){var ne=U.sortIndex-q.sortIndex;return ne!==0?ne:U.id-q.id}if(typeof performance=="object"&&typeof performance.now=="function"){var s=performance;t.unstable_now=function(){return s.now()}}else{var a=Date,o=a.now();t.unstable_now=function(){return a.now()-o}}var l=[],c=[],h=1,f=null,u=3,p=!1,g=!1,S=!1,v=typeof setTimeout=="function"?setTimeout:null,d=typeof clearTimeout=="function"?clearTimeout:null,x=typeof setImmediate<"u"?setImmediate:null;typeof navigator<"u"&&navigator.scheduling!==void 0&&navigator.scheduling.isInputPending!==void 0&&navigator.scheduling.isInputPending.bind(navigator.scheduling);function y(U){for(var q=n(c);q!==null;){if(q.callback===null)i(c);else if(q.startTime<=U)i(c),q.sortIndex=q.expirationTime,e(l,q);else break;q=n(c)}}function M(U){if(S=!1,y(U),!g)if(n(l)!==null)g=!0,Z(E);else{var q=n(c);q!==null&&B(M,q.startTime-U)}}function E(U,q){g=!1,S&&(S=!1,d(_),_=-1),p=!0;var ne=u;try{for(y(q),f=n(l);f!==null&&(!(f.expirationTime>q)||U&&!T());){var ce=f.callback;if(typeof ce=="function"){f.callback=null,u=f.priorityLevel;var ue=ce(f.expirationTime<=q);q=t.unstable_now(),typeof ue=="function"?f.callback=ue:f===n(l)&&i(l),y(q)}else i(l);f=n(l)}if(f!==null)var Le=!0;else{var Ye=n(c);Ye!==null&&B(M,Ye.startTime-q),Le=!1}return Le}finally{f=null,u=ne,p=!1}}var b=!1,C=null,_=-1,R=5,L=-1;function T(){return!(t.unstable_now()-L<R)}function D(){if(C!==null){var U=t.unstable_now();L=U;var q=!0;try{q=C(!0,U)}finally{q?V():(b=!1,C=null)}}else b=!1}var V;if(typeof x=="function")V=function(){x(D)};else if(typeof MessageChannel<"u"){var G=new MessageChannel,k=G.port2;G.port1.onmessage=D,V=function(){k.postMessage(null)}}else V=function(){v(D,0)};function Z(U){C=U,b||(b=!0,V())}function B(U,q){_=v(function(){U(t.unstable_now())},q)}t.unstable_IdlePriority=5,t.unstable_ImmediatePriority=1,t.unstable_LowPriority=4,t.unstable_NormalPriority=3,t.unstable_Profiling=null,t.unstable_UserBlockingPriority=2,t.unstable_cancelCallback=function(U){U.callback=null},t.unstable_continueExecution=function(){g||p||(g=!0,Z(E))},t.unstable_forceFrameRate=function(U){0>U||125<U?console.error("forceFrameRate takes a positive int between 0 and 125, forcing frame rates higher than 125 fps is not supported"):R=0<U?Math.floor(1e3/U):5},t.unstable_getCurrentPriorityLevel=function(){return u},t.unstable_getFirstCallbackNode=function(){return n(l)},t.unstable_next=function(U){switch(u){case 1:case 2:case 3:var q=3;break;default:q=u}var ne=u;u=q;try{return U()}finally{u=ne}},t.unstable_pauseExecution=function(){},t.unstable_requestPaint=function(){},t.unstable_runWithPriority=function(U,q){switch(U){case 1:case 2:case 3:case 4:case 5:break;default:U=3}var ne=u;u=U;try{return q()}finally{u=ne}},t.unstable_scheduleCallback=function(U,q,ne){var ce=t.unstable_now();switch(typeof ne=="object"&&ne!==null?(ne=ne.delay,ne=typeof ne=="number"&&0<ne?ce+ne:ce):ne=ce,U){case 1:var ue=-1;break;case 2:ue=250;break;case 5:ue=1073741823;break;case 4:ue=1e4;break;default:ue=5e3}return ue=ne+ue,U={id:h++,callback:q,priorityLevel:U,startTime:ne,expirationTime:ue,sortIndex:-1},ne>ce?(U.sortIndex=ne,e(c,U),n(l)===null&&U===n(c)&&(S?(d(_),_=-1):S=!0,B(M,ne-ce))):(U.sortIndex=ue,e(l,U),g||p||(g=!0,Z(E))),U},t.unstable_shouldYield=T,t.unstable_wrapCallback=function(U){var q=u;return function(){var ne=u;u=q;try{return U.apply(this,arguments)}finally{u=ne}}}})(E0);w0.exports=E0;var $v=w0.exports;/**
 * @license React
 * react-dom.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var qv=j,An=$v;function de(t){for(var e="https://reactjs.org/docs/error-decoder.html?invariant="+t,n=1;n<arguments.length;n++)e+="&args[]="+encodeURIComponent(arguments[n]);return"Minified React error #"+t+"; visit "+e+" for the full message or use the non-minified dev environment for full errors and additional helpful warnings."}var b0=new Set,Ia={};function $r(t,e){ks(t,e),ks(t+"Capture",e)}function ks(t,e){for(Ia[t]=e,t=0;t<e.length;t++)b0.add(e[t])}var Ii=!(typeof window>"u"||typeof window.document>"u"||typeof window.document.createElement>"u"),Cu=Object.prototype.hasOwnProperty,Yv=/^[:A-Z_a-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD][:A-Z_a-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD\-.0-9\u00B7\u0300-\u036F\u203F-\u2040]*$/,Xh={},$h={};function Kv(t){return Cu.call($h,t)?!0:Cu.call(Xh,t)?!1:Yv.test(t)?$h[t]=!0:(Xh[t]=!0,!1)}function Zv(t,e,n,i){if(n!==null&&n.type===0)return!1;switch(typeof e){case"function":case"symbol":return!0;case"boolean":return i?!1:n!==null?!n.acceptsBooleans:(t=t.toLowerCase().slice(0,5),t!=="data-"&&t!=="aria-");default:return!1}}function Qv(t,e,n,i){if(e===null||typeof e>"u"||Zv(t,e,n,i))return!0;if(i)return!1;if(n!==null)switch(n.type){case 3:return!e;case 4:return e===!1;case 5:return isNaN(e);case 6:return isNaN(e)||1>e}return!1}function un(t,e,n,i,r,s,a){this.acceptsBooleans=e===2||e===3||e===4,this.attributeName=i,this.attributeNamespace=r,this.mustUseProperty=n,this.propertyName=t,this.type=e,this.sanitizeURL=s,this.removeEmptyString=a}var Xt={};"children dangerouslySetInnerHTML defaultValue defaultChecked innerHTML suppressContentEditableWarning suppressHydrationWarning style".split(" ").forEach(function(t){Xt[t]=new un(t,0,!1,t,null,!1,!1)});[["acceptCharset","accept-charset"],["className","class"],["htmlFor","for"],["httpEquiv","http-equiv"]].forEach(function(t){var e=t[0];Xt[e]=new un(e,1,!1,t[1],null,!1,!1)});["contentEditable","draggable","spellCheck","value"].forEach(function(t){Xt[t]=new un(t,2,!1,t.toLowerCase(),null,!1,!1)});["autoReverse","externalResourcesRequired","focusable","preserveAlpha"].forEach(function(t){Xt[t]=new un(t,2,!1,t,null,!1,!1)});"allowFullScreen async autoFocus autoPlay controls default defer disabled disablePictureInPicture disableRemotePlayback formNoValidate hidden loop noModule noValidate open playsInline readOnly required reversed scoped seamless itemScope".split(" ").forEach(function(t){Xt[t]=new un(t,3,!1,t.toLowerCase(),null,!1,!1)});["checked","multiple","muted","selected"].forEach(function(t){Xt[t]=new un(t,3,!0,t,null,!1,!1)});["capture","download"].forEach(function(t){Xt[t]=new un(t,4,!1,t,null,!1,!1)});["cols","rows","size","span"].forEach(function(t){Xt[t]=new un(t,6,!1,t,null,!1,!1)});["rowSpan","start"].forEach(function(t){Xt[t]=new un(t,5,!1,t.toLowerCase(),null,!1,!1)});var _f=/[\-:]([a-z])/g;function yf(t){return t[1].toUpperCase()}"accent-height alignment-baseline arabic-form baseline-shift cap-height clip-path clip-rule color-interpolation color-interpolation-filters color-profile color-rendering dominant-baseline enable-background fill-opacity fill-rule flood-color flood-opacity font-family font-size font-size-adjust font-stretch font-style font-variant font-weight glyph-name glyph-orientation-horizontal glyph-orientation-vertical horiz-adv-x horiz-origin-x image-rendering letter-spacing lighting-color marker-end marker-mid marker-start overline-position overline-thickness paint-order panose-1 pointer-events rendering-intent shape-rendering stop-color stop-opacity strikethrough-position strikethrough-thickness stroke-dasharray stroke-dashoffset stroke-linecap stroke-linejoin stroke-miterlimit stroke-opacity stroke-width text-anchor text-decoration text-rendering underline-position underline-thickness unicode-bidi unicode-range units-per-em v-alphabetic v-hanging v-ideographic v-mathematical vector-effect vert-adv-y vert-origin-x vert-origin-y word-spacing writing-mode xmlns:xlink x-height".split(" ").forEach(function(t){var e=t.replace(_f,yf);Xt[e]=new un(e,1,!1,t,null,!1,!1)});"xlink:actuate xlink:arcrole xlink:role xlink:show xlink:title xlink:type".split(" ").forEach(function(t){var e=t.replace(_f,yf);Xt[e]=new un(e,1,!1,t,"http://www.w3.org/1999/xlink",!1,!1)});["xml:base","xml:lang","xml:space"].forEach(function(t){var e=t.replace(_f,yf);Xt[e]=new un(e,1,!1,t,"http://www.w3.org/XML/1998/namespace",!1,!1)});["tabIndex","crossOrigin"].forEach(function(t){Xt[t]=new un(t,1,!1,t.toLowerCase(),null,!1,!1)});Xt.xlinkHref=new un("xlinkHref",1,!1,"xlink:href","http://www.w3.org/1999/xlink",!0,!1);["src","href","action","formAction"].forEach(function(t){Xt[t]=new un(t,1,!1,t.toLowerCase(),null,!0,!0)});function Sf(t,e,n,i){var r=Xt.hasOwnProperty(e)?Xt[e]:null;(r!==null?r.type!==0:i||!(2<e.length)||e[0]!=="o"&&e[0]!=="O"||e[1]!=="n"&&e[1]!=="N")&&(Qv(e,n,r,i)&&(n=null),i||r===null?Kv(e)&&(n===null?t.removeAttribute(e):t.setAttribute(e,""+n)):r.mustUseProperty?t[r.propertyName]=n===null?r.type===3?!1:"":n:(e=r.attributeName,i=r.attributeNamespace,n===null?t.removeAttribute(e):(r=r.type,n=r===3||r===4&&n===!0?"":""+n,i?t.setAttributeNS(i,e,n):t.setAttribute(e,n))))}var zi=qv.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED,po=Symbol.for("react.element"),ps=Symbol.for("react.portal"),ms=Symbol.for("react.fragment"),Mf=Symbol.for("react.strict_mode"),Ru=Symbol.for("react.profiler"),T0=Symbol.for("react.provider"),A0=Symbol.for("react.context"),wf=Symbol.for("react.forward_ref"),Nu=Symbol.for("react.suspense"),Pu=Symbol.for("react.suspense_list"),Ef=Symbol.for("react.memo"),Zi=Symbol.for("react.lazy"),C0=Symbol.for("react.offscreen"),qh=Symbol.iterator;function ea(t){return t===null||typeof t!="object"?null:(t=qh&&t[qh]||t["@@iterator"],typeof t=="function"?t:null)}var Et=Object.assign,wc;function ga(t){if(wc===void 0)try{throw Error()}catch(n){var e=n.stack.trim().match(/\n( *(at )?)/);wc=e&&e[1]||""}return`
`+wc+t}var Ec=!1;function bc(t,e){if(!t||Ec)return"";Ec=!0;var n=Error.prepareStackTrace;Error.prepareStackTrace=void 0;try{if(e)if(e=function(){throw Error()},Object.defineProperty(e.prototype,"props",{set:function(){throw Error()}}),typeof Reflect=="object"&&Reflect.construct){try{Reflect.construct(e,[])}catch(c){var i=c}Reflect.construct(t,[],e)}else{try{e.call()}catch(c){i=c}t.call(e.prototype)}else{try{throw Error()}catch(c){i=c}t()}}catch(c){if(c&&i&&typeof c.stack=="string"){for(var r=c.stack.split(`
`),s=i.stack.split(`
`),a=r.length-1,o=s.length-1;1<=a&&0<=o&&r[a]!==s[o];)o--;for(;1<=a&&0<=o;a--,o--)if(r[a]!==s[o]){if(a!==1||o!==1)do if(a--,o--,0>o||r[a]!==s[o]){var l=`
`+r[a].replace(" at new "," at ");return t.displayName&&l.includes("<anonymous>")&&(l=l.replace("<anonymous>",t.displayName)),l}while(1<=a&&0<=o);break}}}finally{Ec=!1,Error.prepareStackTrace=n}return(t=t?t.displayName||t.name:"")?ga(t):""}function Jv(t){switch(t.tag){case 5:return ga(t.type);case 16:return ga("Lazy");case 13:return ga("Suspense");case 19:return ga("SuspenseList");case 0:case 2:case 15:return t=bc(t.type,!1),t;case 11:return t=bc(t.type.render,!1),t;case 1:return t=bc(t.type,!0),t;default:return""}}function Lu(t){if(t==null)return null;if(typeof t=="function")return t.displayName||t.name||null;if(typeof t=="string")return t;switch(t){case ms:return"Fragment";case ps:return"Portal";case Ru:return"Profiler";case Mf:return"StrictMode";case Nu:return"Suspense";case Pu:return"SuspenseList"}if(typeof t=="object")switch(t.$$typeof){case A0:return(t.displayName||"Context")+".Consumer";case T0:return(t._context.displayName||"Context")+".Provider";case wf:var e=t.render;return t=t.displayName,t||(t=e.displayName||e.name||"",t=t!==""?"ForwardRef("+t+")":"ForwardRef"),t;case Ef:return e=t.displayName||null,e!==null?e:Lu(t.type)||"Memo";case Zi:e=t._payload,t=t._init;try{return Lu(t(e))}catch{}}return null}function e_(t){var e=t.type;switch(t.tag){case 24:return"Cache";case 9:return(e.displayName||"Context")+".Consumer";case 10:return(e._context.displayName||"Context")+".Provider";case 18:return"DehydratedFragment";case 11:return t=e.render,t=t.displayName||t.name||"",e.displayName||(t!==""?"ForwardRef("+t+")":"ForwardRef");case 7:return"Fragment";case 5:return e;case 4:return"Portal";case 3:return"Root";case 6:return"Text";case 16:return Lu(e);case 8:return e===Mf?"StrictMode":"Mode";case 22:return"Offscreen";case 12:return"Profiler";case 21:return"Scope";case 13:return"Suspense";case 19:return"SuspenseList";case 25:return"TracingMarker";case 1:case 0:case 17:case 2:case 14:case 15:if(typeof e=="function")return e.displayName||e.name||null;if(typeof e=="string")return e}return null}function pr(t){switch(typeof t){case"boolean":case"number":case"string":case"undefined":return t;case"object":return t;default:return""}}function R0(t){var e=t.type;return(t=t.nodeName)&&t.toLowerCase()==="input"&&(e==="checkbox"||e==="radio")}function t_(t){var e=R0(t)?"checked":"value",n=Object.getOwnPropertyDescriptor(t.constructor.prototype,e),i=""+t[e];if(!t.hasOwnProperty(e)&&typeof n<"u"&&typeof n.get=="function"&&typeof n.set=="function"){var r=n.get,s=n.set;return Object.defineProperty(t,e,{configurable:!0,get:function(){return r.call(this)},set:function(a){i=""+a,s.call(this,a)}}),Object.defineProperty(t,e,{enumerable:n.enumerable}),{getValue:function(){return i},setValue:function(a){i=""+a},stopTracking:function(){t._valueTracker=null,delete t[e]}}}}function mo(t){t._valueTracker||(t._valueTracker=t_(t))}function N0(t){if(!t)return!1;var e=t._valueTracker;if(!e)return!0;var n=e.getValue(),i="";return t&&(i=R0(t)?t.checked?"true":"false":t.value),t=i,t!==n?(e.setValue(t),!0):!1}function Sl(t){if(t=t||(typeof document<"u"?document:void 0),typeof t>"u")return null;try{return t.activeElement||t.body}catch{return t.body}}function Du(t,e){var n=e.checked;return Et({},e,{defaultChecked:void 0,defaultValue:void 0,value:void 0,checked:n??t._wrapperState.initialChecked})}function Yh(t,e){var n=e.defaultValue==null?"":e.defaultValue,i=e.checked!=null?e.checked:e.defaultChecked;n=pr(e.value!=null?e.value:n),t._wrapperState={initialChecked:i,initialValue:n,controlled:e.type==="checkbox"||e.type==="radio"?e.checked!=null:e.value!=null}}function P0(t,e){e=e.checked,e!=null&&Sf(t,"checked",e,!1)}function Iu(t,e){P0(t,e);var n=pr(e.value),i=e.type;if(n!=null)i==="number"?(n===0&&t.value===""||t.value!=n)&&(t.value=""+n):t.value!==""+n&&(t.value=""+n);else if(i==="submit"||i==="reset"){t.removeAttribute("value");return}e.hasOwnProperty("value")?Uu(t,e.type,n):e.hasOwnProperty("defaultValue")&&Uu(t,e.type,pr(e.defaultValue)),e.checked==null&&e.defaultChecked!=null&&(t.defaultChecked=!!e.defaultChecked)}function Kh(t,e,n){if(e.hasOwnProperty("value")||e.hasOwnProperty("defaultValue")){var i=e.type;if(!(i!=="submit"&&i!=="reset"||e.value!==void 0&&e.value!==null))return;e=""+t._wrapperState.initialValue,n||e===t.value||(t.value=e),t.defaultValue=e}n=t.name,n!==""&&(t.name=""),t.defaultChecked=!!t._wrapperState.initialChecked,n!==""&&(t.name=n)}function Uu(t,e,n){(e!=="number"||Sl(t.ownerDocument)!==t)&&(n==null?t.defaultValue=""+t._wrapperState.initialValue:t.defaultValue!==""+n&&(t.defaultValue=""+n))}var xa=Array.isArray;function As(t,e,n,i){if(t=t.options,e){e={};for(var r=0;r<n.length;r++)e["$"+n[r]]=!0;for(n=0;n<t.length;n++)r=e.hasOwnProperty("$"+t[n].value),t[n].selected!==r&&(t[n].selected=r),r&&i&&(t[n].defaultSelected=!0)}else{for(n=""+pr(n),e=null,r=0;r<t.length;r++){if(t[r].value===n){t[r].selected=!0,i&&(t[r].defaultSelected=!0);return}e!==null||t[r].disabled||(e=t[r])}e!==null&&(e.selected=!0)}}function ku(t,e){if(e.dangerouslySetInnerHTML!=null)throw Error(de(91));return Et({},e,{value:void 0,defaultValue:void 0,children:""+t._wrapperState.initialValue})}function Zh(t,e){var n=e.value;if(n==null){if(n=e.children,e=e.defaultValue,n!=null){if(e!=null)throw Error(de(92));if(xa(n)){if(1<n.length)throw Error(de(93));n=n[0]}e=n}e==null&&(e=""),n=e}t._wrapperState={initialValue:pr(n)}}function L0(t,e){var n=pr(e.value),i=pr(e.defaultValue);n!=null&&(n=""+n,n!==t.value&&(t.value=n),e.defaultValue==null&&t.defaultValue!==n&&(t.defaultValue=n)),i!=null&&(t.defaultValue=""+i)}function Qh(t){var e=t.textContent;e===t._wrapperState.initialValue&&e!==""&&e!==null&&(t.value=e)}function D0(t){switch(t){case"svg":return"http://www.w3.org/2000/svg";case"math":return"http://www.w3.org/1998/Math/MathML";default:return"http://www.w3.org/1999/xhtml"}}function Fu(t,e){return t==null||t==="http://www.w3.org/1999/xhtml"?D0(e):t==="http://www.w3.org/2000/svg"&&e==="foreignObject"?"http://www.w3.org/1999/xhtml":t}var go,I0=function(t){return typeof MSApp<"u"&&MSApp.execUnsafeLocalFunction?function(e,n,i,r){MSApp.execUnsafeLocalFunction(function(){return t(e,n,i,r)})}:t}(function(t,e){if(t.namespaceURI!=="http://www.w3.org/2000/svg"||"innerHTML"in t)t.innerHTML=e;else{for(go=go||document.createElement("div"),go.innerHTML="<svg>"+e.valueOf().toString()+"</svg>",e=go.firstChild;t.firstChild;)t.removeChild(t.firstChild);for(;e.firstChild;)t.appendChild(e.firstChild)}});function Ua(t,e){if(e){var n=t.firstChild;if(n&&n===t.lastChild&&n.nodeType===3){n.nodeValue=e;return}}t.textContent=e}var Ma={animationIterationCount:!0,aspectRatio:!0,borderImageOutset:!0,borderImageSlice:!0,borderImageWidth:!0,boxFlex:!0,boxFlexGroup:!0,boxOrdinalGroup:!0,columnCount:!0,columns:!0,flex:!0,flexGrow:!0,flexPositive:!0,flexShrink:!0,flexNegative:!0,flexOrder:!0,gridArea:!0,gridRow:!0,gridRowEnd:!0,gridRowSpan:!0,gridRowStart:!0,gridColumn:!0,gridColumnEnd:!0,gridColumnSpan:!0,gridColumnStart:!0,fontWeight:!0,lineClamp:!0,lineHeight:!0,opacity:!0,order:!0,orphans:!0,tabSize:!0,widows:!0,zIndex:!0,zoom:!0,fillOpacity:!0,floodOpacity:!0,stopOpacity:!0,strokeDasharray:!0,strokeDashoffset:!0,strokeMiterlimit:!0,strokeOpacity:!0,strokeWidth:!0},n_=["Webkit","ms","Moz","O"];Object.keys(Ma).forEach(function(t){n_.forEach(function(e){e=e+t.charAt(0).toUpperCase()+t.substring(1),Ma[e]=Ma[t]})});function U0(t,e,n){return e==null||typeof e=="boolean"||e===""?"":n||typeof e!="number"||e===0||Ma.hasOwnProperty(t)&&Ma[t]?(""+e).trim():e+"px"}function k0(t,e){t=t.style;for(var n in e)if(e.hasOwnProperty(n)){var i=n.indexOf("--")===0,r=U0(n,e[n],i);n==="float"&&(n="cssFloat"),i?t.setProperty(n,r):t[n]=r}}var i_=Et({menuitem:!0},{area:!0,base:!0,br:!0,col:!0,embed:!0,hr:!0,img:!0,input:!0,keygen:!0,link:!0,meta:!0,param:!0,source:!0,track:!0,wbr:!0});function Ou(t,e){if(e){if(i_[t]&&(e.children!=null||e.dangerouslySetInnerHTML!=null))throw Error(de(137,t));if(e.dangerouslySetInnerHTML!=null){if(e.children!=null)throw Error(de(60));if(typeof e.dangerouslySetInnerHTML!="object"||!("__html"in e.dangerouslySetInnerHTML))throw Error(de(61))}if(e.style!=null&&typeof e.style!="object")throw Error(de(62))}}function Bu(t,e){if(t.indexOf("-")===-1)return typeof e.is=="string";switch(t){case"annotation-xml":case"color-profile":case"font-face":case"font-face-src":case"font-face-uri":case"font-face-format":case"font-face-name":case"missing-glyph":return!1;default:return!0}}var zu=null;function bf(t){return t=t.target||t.srcElement||window,t.correspondingUseElement&&(t=t.correspondingUseElement),t.nodeType===3?t.parentNode:t}var Vu=null,Cs=null,Rs=null;function Jh(t){if(t=so(t)){if(typeof Vu!="function")throw Error(de(280));var e=t.stateNode;e&&(e=rc(e),Vu(t.stateNode,t.type,e))}}function F0(t){Cs?Rs?Rs.push(t):Rs=[t]:Cs=t}function O0(){if(Cs){var t=Cs,e=Rs;if(Rs=Cs=null,Jh(t),e)for(t=0;t<e.length;t++)Jh(e[t])}}function B0(t,e){return t(e)}function z0(){}var Tc=!1;function V0(t,e,n){if(Tc)return t(e,n);Tc=!0;try{return B0(t,e,n)}finally{Tc=!1,(Cs!==null||Rs!==null)&&(z0(),O0())}}function ka(t,e){var n=t.stateNode;if(n===null)return null;var i=rc(n);if(i===null)return null;n=i[e];e:switch(e){case"onClick":case"onClickCapture":case"onDoubleClick":case"onDoubleClickCapture":case"onMouseDown":case"onMouseDownCapture":case"onMouseMove":case"onMouseMoveCapture":case"onMouseUp":case"onMouseUpCapture":case"onMouseEnter":(i=!i.disabled)||(t=t.type,i=!(t==="button"||t==="input"||t==="select"||t==="textarea")),t=!i;break e;default:t=!1}if(t)return null;if(n&&typeof n!="function")throw Error(de(231,e,typeof n));return n}var Hu=!1;if(Ii)try{var ta={};Object.defineProperty(ta,"passive",{get:function(){Hu=!0}}),window.addEventListener("test",ta,ta),window.removeEventListener("test",ta,ta)}catch{Hu=!1}function r_(t,e,n,i,r,s,a,o,l){var c=Array.prototype.slice.call(arguments,3);try{e.apply(n,c)}catch(h){this.onError(h)}}var wa=!1,Ml=null,wl=!1,Gu=null,s_={onError:function(t){wa=!0,Ml=t}};function a_(t,e,n,i,r,s,a,o,l){wa=!1,Ml=null,r_.apply(s_,arguments)}function o_(t,e,n,i,r,s,a,o,l){if(a_.apply(this,arguments),wa){if(wa){var c=Ml;wa=!1,Ml=null}else throw Error(de(198));wl||(wl=!0,Gu=c)}}function qr(t){var e=t,n=t;if(t.alternate)for(;e.return;)e=e.return;else{t=e;do e=t,e.flags&4098&&(n=e.return),t=e.return;while(t)}return e.tag===3?n:null}function H0(t){if(t.tag===13){var e=t.memoizedState;if(e===null&&(t=t.alternate,t!==null&&(e=t.memoizedState)),e!==null)return e.dehydrated}return null}function ep(t){if(qr(t)!==t)throw Error(de(188))}function l_(t){var e=t.alternate;if(!e){if(e=qr(t),e===null)throw Error(de(188));return e!==t?null:t}for(var n=t,i=e;;){var r=n.return;if(r===null)break;var s=r.alternate;if(s===null){if(i=r.return,i!==null){n=i;continue}break}if(r.child===s.child){for(s=r.child;s;){if(s===n)return ep(r),t;if(s===i)return ep(r),e;s=s.sibling}throw Error(de(188))}if(n.return!==i.return)n=r,i=s;else{for(var a=!1,o=r.child;o;){if(o===n){a=!0,n=r,i=s;break}if(o===i){a=!0,i=r,n=s;break}o=o.sibling}if(!a){for(o=s.child;o;){if(o===n){a=!0,n=s,i=r;break}if(o===i){a=!0,i=s,n=r;break}o=o.sibling}if(!a)throw Error(de(189))}}if(n.alternate!==i)throw Error(de(190))}if(n.tag!==3)throw Error(de(188));return n.stateNode.current===n?t:e}function G0(t){return t=l_(t),t!==null?W0(t):null}function W0(t){if(t.tag===5||t.tag===6)return t;for(t=t.child;t!==null;){var e=W0(t);if(e!==null)return e;t=t.sibling}return null}var j0=An.unstable_scheduleCallback,tp=An.unstable_cancelCallback,c_=An.unstable_shouldYield,u_=An.unstable_requestPaint,Nt=An.unstable_now,d_=An.unstable_getCurrentPriorityLevel,Tf=An.unstable_ImmediatePriority,X0=An.unstable_UserBlockingPriority,El=An.unstable_NormalPriority,f_=An.unstable_LowPriority,$0=An.unstable_IdlePriority,ec=null,pi=null;function h_(t){if(pi&&typeof pi.onCommitFiberRoot=="function")try{pi.onCommitFiberRoot(ec,t,void 0,(t.current.flags&128)===128)}catch{}}var Jn=Math.clz32?Math.clz32:g_,p_=Math.log,m_=Math.LN2;function g_(t){return t>>>=0,t===0?32:31-(p_(t)/m_|0)|0}var xo=64,vo=4194304;function va(t){switch(t&-t){case 1:return 1;case 2:return 2;case 4:return 4;case 8:return 8;case 16:return 16;case 32:return 32;case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:return t&4194240;case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:return t&130023424;case 134217728:return 134217728;case 268435456:return 268435456;case 536870912:return 536870912;case 1073741824:return 1073741824;default:return t}}function bl(t,e){var n=t.pendingLanes;if(n===0)return 0;var i=0,r=t.suspendedLanes,s=t.pingedLanes,a=n&268435455;if(a!==0){var o=a&~r;o!==0?i=va(o):(s&=a,s!==0&&(i=va(s)))}else a=n&~r,a!==0?i=va(a):s!==0&&(i=va(s));if(i===0)return 0;if(e!==0&&e!==i&&!(e&r)&&(r=i&-i,s=e&-e,r>=s||r===16&&(s&4194240)!==0))return e;if(i&4&&(i|=n&16),e=t.entangledLanes,e!==0)for(t=t.entanglements,e&=i;0<e;)n=31-Jn(e),r=1<<n,i|=t[n],e&=~r;return i}function x_(t,e){switch(t){case 1:case 2:case 4:return e+250;case 8:case 16:case 32:case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:return e+5e3;case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:return-1;case 134217728:case 268435456:case 536870912:case 1073741824:return-1;default:return-1}}function v_(t,e){for(var n=t.suspendedLanes,i=t.pingedLanes,r=t.expirationTimes,s=t.pendingLanes;0<s;){var a=31-Jn(s),o=1<<a,l=r[a];l===-1?(!(o&n)||o&i)&&(r[a]=x_(o,e)):l<=e&&(t.expiredLanes|=o),s&=~o}}function Wu(t){return t=t.pendingLanes&-1073741825,t!==0?t:t&1073741824?1073741824:0}function q0(){var t=xo;return xo<<=1,!(xo&4194240)&&(xo=64),t}function Ac(t){for(var e=[],n=0;31>n;n++)e.push(t);return e}function io(t,e,n){t.pendingLanes|=e,e!==536870912&&(t.suspendedLanes=0,t.pingedLanes=0),t=t.eventTimes,e=31-Jn(e),t[e]=n}function __(t,e){var n=t.pendingLanes&~e;t.pendingLanes=e,t.suspendedLanes=0,t.pingedLanes=0,t.expiredLanes&=e,t.mutableReadLanes&=e,t.entangledLanes&=e,e=t.entanglements;var i=t.eventTimes;for(t=t.expirationTimes;0<n;){var r=31-Jn(n),s=1<<r;e[r]=0,i[r]=-1,t[r]=-1,n&=~s}}function Af(t,e){var n=t.entangledLanes|=e;for(t=t.entanglements;n;){var i=31-Jn(n),r=1<<i;r&e|t[i]&e&&(t[i]|=e),n&=~r}}var ft=0;function Y0(t){return t&=-t,1<t?4<t?t&268435455?16:536870912:4:1}var K0,Cf,Z0,Q0,J0,ju=!1,_o=[],ar=null,or=null,lr=null,Fa=new Map,Oa=new Map,er=[],y_="mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset submit".split(" ");function np(t,e){switch(t){case"focusin":case"focusout":ar=null;break;case"dragenter":case"dragleave":or=null;break;case"mouseover":case"mouseout":lr=null;break;case"pointerover":case"pointerout":Fa.delete(e.pointerId);break;case"gotpointercapture":case"lostpointercapture":Oa.delete(e.pointerId)}}function na(t,e,n,i,r,s){return t===null||t.nativeEvent!==s?(t={blockedOn:e,domEventName:n,eventSystemFlags:i,nativeEvent:s,targetContainers:[r]},e!==null&&(e=so(e),e!==null&&Cf(e)),t):(t.eventSystemFlags|=i,e=t.targetContainers,r!==null&&e.indexOf(r)===-1&&e.push(r),t)}function S_(t,e,n,i,r){switch(e){case"focusin":return ar=na(ar,t,e,n,i,r),!0;case"dragenter":return or=na(or,t,e,n,i,r),!0;case"mouseover":return lr=na(lr,t,e,n,i,r),!0;case"pointerover":var s=r.pointerId;return Fa.set(s,na(Fa.get(s)||null,t,e,n,i,r)),!0;case"gotpointercapture":return s=r.pointerId,Oa.set(s,na(Oa.get(s)||null,t,e,n,i,r)),!0}return!1}function eg(t){var e=Pr(t.target);if(e!==null){var n=qr(e);if(n!==null){if(e=n.tag,e===13){if(e=H0(n),e!==null){t.blockedOn=e,J0(t.priority,function(){Z0(n)});return}}else if(e===3&&n.stateNode.current.memoizedState.isDehydrated){t.blockedOn=n.tag===3?n.stateNode.containerInfo:null;return}}}t.blockedOn=null}function rl(t){if(t.blockedOn!==null)return!1;for(var e=t.targetContainers;0<e.length;){var n=Xu(t.domEventName,t.eventSystemFlags,e[0],t.nativeEvent);if(n===null){n=t.nativeEvent;var i=new n.constructor(n.type,n);zu=i,n.target.dispatchEvent(i),zu=null}else return e=so(n),e!==null&&Cf(e),t.blockedOn=n,!1;e.shift()}return!0}function ip(t,e,n){rl(t)&&n.delete(e)}function M_(){ju=!1,ar!==null&&rl(ar)&&(ar=null),or!==null&&rl(or)&&(or=null),lr!==null&&rl(lr)&&(lr=null),Fa.forEach(ip),Oa.forEach(ip)}function ia(t,e){t.blockedOn===e&&(t.blockedOn=null,ju||(ju=!0,An.unstable_scheduleCallback(An.unstable_NormalPriority,M_)))}function Ba(t){function e(r){return ia(r,t)}if(0<_o.length){ia(_o[0],t);for(var n=1;n<_o.length;n++){var i=_o[n];i.blockedOn===t&&(i.blockedOn=null)}}for(ar!==null&&ia(ar,t),or!==null&&ia(or,t),lr!==null&&ia(lr,t),Fa.forEach(e),Oa.forEach(e),n=0;n<er.length;n++)i=er[n],i.blockedOn===t&&(i.blockedOn=null);for(;0<er.length&&(n=er[0],n.blockedOn===null);)eg(n),n.blockedOn===null&&er.shift()}var Ns=zi.ReactCurrentBatchConfig,Tl=!0;function w_(t,e,n,i){var r=ft,s=Ns.transition;Ns.transition=null;try{ft=1,Rf(t,e,n,i)}finally{ft=r,Ns.transition=s}}function E_(t,e,n,i){var r=ft,s=Ns.transition;Ns.transition=null;try{ft=4,Rf(t,e,n,i)}finally{ft=r,Ns.transition=s}}function Rf(t,e,n,i){if(Tl){var r=Xu(t,e,n,i);if(r===null)Fc(t,e,i,Al,n),np(t,i);else if(S_(r,t,e,n,i))i.stopPropagation();else if(np(t,i),e&4&&-1<y_.indexOf(t)){for(;r!==null;){var s=so(r);if(s!==null&&K0(s),s=Xu(t,e,n,i),s===null&&Fc(t,e,i,Al,n),s===r)break;r=s}r!==null&&i.stopPropagation()}else Fc(t,e,i,null,n)}}var Al=null;function Xu(t,e,n,i){if(Al=null,t=bf(i),t=Pr(t),t!==null)if(e=qr(t),e===null)t=null;else if(n=e.tag,n===13){if(t=H0(e),t!==null)return t;t=null}else if(n===3){if(e.stateNode.current.memoizedState.isDehydrated)return e.tag===3?e.stateNode.containerInfo:null;t=null}else e!==t&&(t=null);return Al=t,null}function tg(t){switch(t){case"cancel":case"click":case"close":case"contextmenu":case"copy":case"cut":case"auxclick":case"dblclick":case"dragend":case"dragstart":case"drop":case"focusin":case"focusout":case"input":case"invalid":case"keydown":case"keypress":case"keyup":case"mousedown":case"mouseup":case"paste":case"pause":case"play":case"pointercancel":case"pointerdown":case"pointerup":case"ratechange":case"reset":case"resize":case"seeked":case"submit":case"touchcancel":case"touchend":case"touchstart":case"volumechange":case"change":case"selectionchange":case"textInput":case"compositionstart":case"compositionend":case"compositionupdate":case"beforeblur":case"afterblur":case"beforeinput":case"blur":case"fullscreenchange":case"focus":case"hashchange":case"popstate":case"select":case"selectstart":return 1;case"drag":case"dragenter":case"dragexit":case"dragleave":case"dragover":case"mousemove":case"mouseout":case"mouseover":case"pointermove":case"pointerout":case"pointerover":case"scroll":case"toggle":case"touchmove":case"wheel":case"mouseenter":case"mouseleave":case"pointerenter":case"pointerleave":return 4;case"message":switch(d_()){case Tf:return 1;case X0:return 4;case El:case f_:return 16;case $0:return 536870912;default:return 16}default:return 16}}var ir=null,Nf=null,sl=null;function ng(){if(sl)return sl;var t,e=Nf,n=e.length,i,r="value"in ir?ir.value:ir.textContent,s=r.length;for(t=0;t<n&&e[t]===r[t];t++);var a=n-t;for(i=1;i<=a&&e[n-i]===r[s-i];i++);return sl=r.slice(t,1<i?1-i:void 0)}function al(t){var e=t.keyCode;return"charCode"in t?(t=t.charCode,t===0&&e===13&&(t=13)):t=e,t===10&&(t=13),32<=t||t===13?t:0}function yo(){return!0}function rp(){return!1}function Rn(t){function e(n,i,r,s,a){this._reactName=n,this._targetInst=r,this.type=i,this.nativeEvent=s,this.target=a,this.currentTarget=null;for(var o in t)t.hasOwnProperty(o)&&(n=t[o],this[o]=n?n(s):s[o]);return this.isDefaultPrevented=(s.defaultPrevented!=null?s.defaultPrevented:s.returnValue===!1)?yo:rp,this.isPropagationStopped=rp,this}return Et(e.prototype,{preventDefault:function(){this.defaultPrevented=!0;var n=this.nativeEvent;n&&(n.preventDefault?n.preventDefault():typeof n.returnValue!="unknown"&&(n.returnValue=!1),this.isDefaultPrevented=yo)},stopPropagation:function(){var n=this.nativeEvent;n&&(n.stopPropagation?n.stopPropagation():typeof n.cancelBubble!="unknown"&&(n.cancelBubble=!0),this.isPropagationStopped=yo)},persist:function(){},isPersistent:yo}),e}var Ys={eventPhase:0,bubbles:0,cancelable:0,timeStamp:function(t){return t.timeStamp||Date.now()},defaultPrevented:0,isTrusted:0},Pf=Rn(Ys),ro=Et({},Ys,{view:0,detail:0}),b_=Rn(ro),Cc,Rc,ra,tc=Et({},ro,{screenX:0,screenY:0,clientX:0,clientY:0,pageX:0,pageY:0,ctrlKey:0,shiftKey:0,altKey:0,metaKey:0,getModifierState:Lf,button:0,buttons:0,relatedTarget:function(t){return t.relatedTarget===void 0?t.fromElement===t.srcElement?t.toElement:t.fromElement:t.relatedTarget},movementX:function(t){return"movementX"in t?t.movementX:(t!==ra&&(ra&&t.type==="mousemove"?(Cc=t.screenX-ra.screenX,Rc=t.screenY-ra.screenY):Rc=Cc=0,ra=t),Cc)},movementY:function(t){return"movementY"in t?t.movementY:Rc}}),sp=Rn(tc),T_=Et({},tc,{dataTransfer:0}),A_=Rn(T_),C_=Et({},ro,{relatedTarget:0}),Nc=Rn(C_),R_=Et({},Ys,{animationName:0,elapsedTime:0,pseudoElement:0}),N_=Rn(R_),P_=Et({},Ys,{clipboardData:function(t){return"clipboardData"in t?t.clipboardData:window.clipboardData}}),L_=Rn(P_),D_=Et({},Ys,{data:0}),ap=Rn(D_),I_={Esc:"Escape",Spacebar:" ",Left:"ArrowLeft",Up:"ArrowUp",Right:"ArrowRight",Down:"ArrowDown",Del:"Delete",Win:"OS",Menu:"ContextMenu",Apps:"ContextMenu",Scroll:"ScrollLock",MozPrintableKey:"Unidentified"},U_={8:"Backspace",9:"Tab",12:"Clear",13:"Enter",16:"Shift",17:"Control",18:"Alt",19:"Pause",20:"CapsLock",27:"Escape",32:" ",33:"PageUp",34:"PageDown",35:"End",36:"Home",37:"ArrowLeft",38:"ArrowUp",39:"ArrowRight",40:"ArrowDown",45:"Insert",46:"Delete",112:"F1",113:"F2",114:"F3",115:"F4",116:"F5",117:"F6",118:"F7",119:"F8",120:"F9",121:"F10",122:"F11",123:"F12",144:"NumLock",145:"ScrollLock",224:"Meta"},k_={Alt:"altKey",Control:"ctrlKey",Meta:"metaKey",Shift:"shiftKey"};function F_(t){var e=this.nativeEvent;return e.getModifierState?e.getModifierState(t):(t=k_[t])?!!e[t]:!1}function Lf(){return F_}var O_=Et({},ro,{key:function(t){if(t.key){var e=I_[t.key]||t.key;if(e!=="Unidentified")return e}return t.type==="keypress"?(t=al(t),t===13?"Enter":String.fromCharCode(t)):t.type==="keydown"||t.type==="keyup"?U_[t.keyCode]||"Unidentified":""},code:0,location:0,ctrlKey:0,shiftKey:0,altKey:0,metaKey:0,repeat:0,locale:0,getModifierState:Lf,charCode:function(t){return t.type==="keypress"?al(t):0},keyCode:function(t){return t.type==="keydown"||t.type==="keyup"?t.keyCode:0},which:function(t){return t.type==="keypress"?al(t):t.type==="keydown"||t.type==="keyup"?t.keyCode:0}}),B_=Rn(O_),z_=Et({},tc,{pointerId:0,width:0,height:0,pressure:0,tangentialPressure:0,tiltX:0,tiltY:0,twist:0,pointerType:0,isPrimary:0}),op=Rn(z_),V_=Et({},ro,{touches:0,targetTouches:0,changedTouches:0,altKey:0,metaKey:0,ctrlKey:0,shiftKey:0,getModifierState:Lf}),H_=Rn(V_),G_=Et({},Ys,{propertyName:0,elapsedTime:0,pseudoElement:0}),W_=Rn(G_),j_=Et({},tc,{deltaX:function(t){return"deltaX"in t?t.deltaX:"wheelDeltaX"in t?-t.wheelDeltaX:0},deltaY:function(t){return"deltaY"in t?t.deltaY:"wheelDeltaY"in t?-t.wheelDeltaY:"wheelDelta"in t?-t.wheelDelta:0},deltaZ:0,deltaMode:0}),X_=Rn(j_),$_=[9,13,27,32],Df=Ii&&"CompositionEvent"in window,Ea=null;Ii&&"documentMode"in document&&(Ea=document.documentMode);var q_=Ii&&"TextEvent"in window&&!Ea,ig=Ii&&(!Df||Ea&&8<Ea&&11>=Ea),lp=" ",cp=!1;function rg(t,e){switch(t){case"keyup":return $_.indexOf(e.keyCode)!==-1;case"keydown":return e.keyCode!==229;case"keypress":case"mousedown":case"focusout":return!0;default:return!1}}function sg(t){return t=t.detail,typeof t=="object"&&"data"in t?t.data:null}var gs=!1;function Y_(t,e){switch(t){case"compositionend":return sg(e);case"keypress":return e.which!==32?null:(cp=!0,lp);case"textInput":return t=e.data,t===lp&&cp?null:t;default:return null}}function K_(t,e){if(gs)return t==="compositionend"||!Df&&rg(t,e)?(t=ng(),sl=Nf=ir=null,gs=!1,t):null;switch(t){case"paste":return null;case"keypress":if(!(e.ctrlKey||e.altKey||e.metaKey)||e.ctrlKey&&e.altKey){if(e.char&&1<e.char.length)return e.char;if(e.which)return String.fromCharCode(e.which)}return null;case"compositionend":return ig&&e.locale!=="ko"?null:e.data;default:return null}}var Z_={color:!0,date:!0,datetime:!0,"datetime-local":!0,email:!0,month:!0,number:!0,password:!0,range:!0,search:!0,tel:!0,text:!0,time:!0,url:!0,week:!0};function up(t){var e=t&&t.nodeName&&t.nodeName.toLowerCase();return e==="input"?!!Z_[t.type]:e==="textarea"}function ag(t,e,n,i){F0(i),e=Cl(e,"onChange"),0<e.length&&(n=new Pf("onChange","change",null,n,i),t.push({event:n,listeners:e}))}var ba=null,za=null;function Q_(t){xg(t,0)}function nc(t){var e=_s(t);if(N0(e))return t}function J_(t,e){if(t==="change")return e}var og=!1;if(Ii){var Pc;if(Ii){var Lc="oninput"in document;if(!Lc){var dp=document.createElement("div");dp.setAttribute("oninput","return;"),Lc=typeof dp.oninput=="function"}Pc=Lc}else Pc=!1;og=Pc&&(!document.documentMode||9<document.documentMode)}function fp(){ba&&(ba.detachEvent("onpropertychange",lg),za=ba=null)}function lg(t){if(t.propertyName==="value"&&nc(za)){var e=[];ag(e,za,t,bf(t)),V0(Q_,e)}}function ey(t,e,n){t==="focusin"?(fp(),ba=e,za=n,ba.attachEvent("onpropertychange",lg)):t==="focusout"&&fp()}function ty(t){if(t==="selectionchange"||t==="keyup"||t==="keydown")return nc(za)}function ny(t,e){if(t==="click")return nc(e)}function iy(t,e){if(t==="input"||t==="change")return nc(e)}function ry(t,e){return t===e&&(t!==0||1/t===1/e)||t!==t&&e!==e}var ti=typeof Object.is=="function"?Object.is:ry;function Va(t,e){if(ti(t,e))return!0;if(typeof t!="object"||t===null||typeof e!="object"||e===null)return!1;var n=Object.keys(t),i=Object.keys(e);if(n.length!==i.length)return!1;for(i=0;i<n.length;i++){var r=n[i];if(!Cu.call(e,r)||!ti(t[r],e[r]))return!1}return!0}function hp(t){for(;t&&t.firstChild;)t=t.firstChild;return t}function pp(t,e){var n=hp(t);t=0;for(var i;n;){if(n.nodeType===3){if(i=t+n.textContent.length,t<=e&&i>=e)return{node:n,offset:e-t};t=i}e:{for(;n;){if(n.nextSibling){n=n.nextSibling;break e}n=n.parentNode}n=void 0}n=hp(n)}}function cg(t,e){return t&&e?t===e?!0:t&&t.nodeType===3?!1:e&&e.nodeType===3?cg(t,e.parentNode):"contains"in t?t.contains(e):t.compareDocumentPosition?!!(t.compareDocumentPosition(e)&16):!1:!1}function ug(){for(var t=window,e=Sl();e instanceof t.HTMLIFrameElement;){try{var n=typeof e.contentWindow.location.href=="string"}catch{n=!1}if(n)t=e.contentWindow;else break;e=Sl(t.document)}return e}function If(t){var e=t&&t.nodeName&&t.nodeName.toLowerCase();return e&&(e==="input"&&(t.type==="text"||t.type==="search"||t.type==="tel"||t.type==="url"||t.type==="password")||e==="textarea"||t.contentEditable==="true")}function sy(t){var e=ug(),n=t.focusedElem,i=t.selectionRange;if(e!==n&&n&&n.ownerDocument&&cg(n.ownerDocument.documentElement,n)){if(i!==null&&If(n)){if(e=i.start,t=i.end,t===void 0&&(t=e),"selectionStart"in n)n.selectionStart=e,n.selectionEnd=Math.min(t,n.value.length);else if(t=(e=n.ownerDocument||document)&&e.defaultView||window,t.getSelection){t=t.getSelection();var r=n.textContent.length,s=Math.min(i.start,r);i=i.end===void 0?s:Math.min(i.end,r),!t.extend&&s>i&&(r=i,i=s,s=r),r=pp(n,s);var a=pp(n,i);r&&a&&(t.rangeCount!==1||t.anchorNode!==r.node||t.anchorOffset!==r.offset||t.focusNode!==a.node||t.focusOffset!==a.offset)&&(e=e.createRange(),e.setStart(r.node,r.offset),t.removeAllRanges(),s>i?(t.addRange(e),t.extend(a.node,a.offset)):(e.setEnd(a.node,a.offset),t.addRange(e)))}}for(e=[],t=n;t=t.parentNode;)t.nodeType===1&&e.push({element:t,left:t.scrollLeft,top:t.scrollTop});for(typeof n.focus=="function"&&n.focus(),n=0;n<e.length;n++)t=e[n],t.element.scrollLeft=t.left,t.element.scrollTop=t.top}}var ay=Ii&&"documentMode"in document&&11>=document.documentMode,xs=null,$u=null,Ta=null,qu=!1;function mp(t,e,n){var i=n.window===n?n.document:n.nodeType===9?n:n.ownerDocument;qu||xs==null||xs!==Sl(i)||(i=xs,"selectionStart"in i&&If(i)?i={start:i.selectionStart,end:i.selectionEnd}:(i=(i.ownerDocument&&i.ownerDocument.defaultView||window).getSelection(),i={anchorNode:i.anchorNode,anchorOffset:i.anchorOffset,focusNode:i.focusNode,focusOffset:i.focusOffset}),Ta&&Va(Ta,i)||(Ta=i,i=Cl($u,"onSelect"),0<i.length&&(e=new Pf("onSelect","select",null,e,n),t.push({event:e,listeners:i}),e.target=xs)))}function So(t,e){var n={};return n[t.toLowerCase()]=e.toLowerCase(),n["Webkit"+t]="webkit"+e,n["Moz"+t]="moz"+e,n}var vs={animationend:So("Animation","AnimationEnd"),animationiteration:So("Animation","AnimationIteration"),animationstart:So("Animation","AnimationStart"),transitionend:So("Transition","TransitionEnd")},Dc={},dg={};Ii&&(dg=document.createElement("div").style,"AnimationEvent"in window||(delete vs.animationend.animation,delete vs.animationiteration.animation,delete vs.animationstart.animation),"TransitionEvent"in window||delete vs.transitionend.transition);function ic(t){if(Dc[t])return Dc[t];if(!vs[t])return t;var e=vs[t],n;for(n in e)if(e.hasOwnProperty(n)&&n in dg)return Dc[t]=e[n];return t}var fg=ic("animationend"),hg=ic("animationiteration"),pg=ic("animationstart"),mg=ic("transitionend"),gg=new Map,gp="abort auxClick cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(" ");function xr(t,e){gg.set(t,e),$r(e,[t])}for(var Ic=0;Ic<gp.length;Ic++){var Uc=gp[Ic],oy=Uc.toLowerCase(),ly=Uc[0].toUpperCase()+Uc.slice(1);xr(oy,"on"+ly)}xr(fg,"onAnimationEnd");xr(hg,"onAnimationIteration");xr(pg,"onAnimationStart");xr("dblclick","onDoubleClick");xr("focusin","onFocus");xr("focusout","onBlur");xr(mg,"onTransitionEnd");ks("onMouseEnter",["mouseout","mouseover"]);ks("onMouseLeave",["mouseout","mouseover"]);ks("onPointerEnter",["pointerout","pointerover"]);ks("onPointerLeave",["pointerout","pointerover"]);$r("onChange","change click focusin focusout input keydown keyup selectionchange".split(" "));$r("onSelect","focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(" "));$r("onBeforeInput",["compositionend","keypress","textInput","paste"]);$r("onCompositionEnd","compositionend focusout keydown keypress keyup mousedown".split(" "));$r("onCompositionStart","compositionstart focusout keydown keypress keyup mousedown".split(" "));$r("onCompositionUpdate","compositionupdate focusout keydown keypress keyup mousedown".split(" "));var _a="abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(" "),cy=new Set("cancel close invalid load scroll toggle".split(" ").concat(_a));function xp(t,e,n){var i=t.type||"unknown-event";t.currentTarget=n,o_(i,e,void 0,t),t.currentTarget=null}function xg(t,e){e=(e&4)!==0;for(var n=0;n<t.length;n++){var i=t[n],r=i.event;i=i.listeners;e:{var s=void 0;if(e)for(var a=i.length-1;0<=a;a--){var o=i[a],l=o.instance,c=o.currentTarget;if(o=o.listener,l!==s&&r.isPropagationStopped())break e;xp(r,o,c),s=l}else for(a=0;a<i.length;a++){if(o=i[a],l=o.instance,c=o.currentTarget,o=o.listener,l!==s&&r.isPropagationStopped())break e;xp(r,o,c),s=l}}}if(wl)throw t=Gu,wl=!1,Gu=null,t}function _t(t,e){var n=e[Ju];n===void 0&&(n=e[Ju]=new Set);var i=t+"__bubble";n.has(i)||(vg(e,t,2,!1),n.add(i))}function kc(t,e,n){var i=0;e&&(i|=4),vg(n,t,i,e)}var Mo="_reactListening"+Math.random().toString(36).slice(2);function Ha(t){if(!t[Mo]){t[Mo]=!0,b0.forEach(function(n){n!=="selectionchange"&&(cy.has(n)||kc(n,!1,t),kc(n,!0,t))});var e=t.nodeType===9?t:t.ownerDocument;e===null||e[Mo]||(e[Mo]=!0,kc("selectionchange",!1,e))}}function vg(t,e,n,i){switch(tg(e)){case 1:var r=w_;break;case 4:r=E_;break;default:r=Rf}n=r.bind(null,e,n,t),r=void 0,!Hu||e!=="touchstart"&&e!=="touchmove"&&e!=="wheel"||(r=!0),i?r!==void 0?t.addEventListener(e,n,{capture:!0,passive:r}):t.addEventListener(e,n,!0):r!==void 0?t.addEventListener(e,n,{passive:r}):t.addEventListener(e,n,!1)}function Fc(t,e,n,i,r){var s=i;if(!(e&1)&&!(e&2)&&i!==null)e:for(;;){if(i===null)return;var a=i.tag;if(a===3||a===4){var o=i.stateNode.containerInfo;if(o===r||o.nodeType===8&&o.parentNode===r)break;if(a===4)for(a=i.return;a!==null;){var l=a.tag;if((l===3||l===4)&&(l=a.stateNode.containerInfo,l===r||l.nodeType===8&&l.parentNode===r))return;a=a.return}for(;o!==null;){if(a=Pr(o),a===null)return;if(l=a.tag,l===5||l===6){i=s=a;continue e}o=o.parentNode}}i=i.return}V0(function(){var c=s,h=bf(n),f=[];e:{var u=gg.get(t);if(u!==void 0){var p=Pf,g=t;switch(t){case"keypress":if(al(n)===0)break e;case"keydown":case"keyup":p=B_;break;case"focusin":g="focus",p=Nc;break;case"focusout":g="blur",p=Nc;break;case"beforeblur":case"afterblur":p=Nc;break;case"click":if(n.button===2)break e;case"auxclick":case"dblclick":case"mousedown":case"mousemove":case"mouseup":case"mouseout":case"mouseover":case"contextmenu":p=sp;break;case"drag":case"dragend":case"dragenter":case"dragexit":case"dragleave":case"dragover":case"dragstart":case"drop":p=A_;break;case"touchcancel":case"touchend":case"touchmove":case"touchstart":p=H_;break;case fg:case hg:case pg:p=N_;break;case mg:p=W_;break;case"scroll":p=b_;break;case"wheel":p=X_;break;case"copy":case"cut":case"paste":p=L_;break;case"gotpointercapture":case"lostpointercapture":case"pointercancel":case"pointerdown":case"pointermove":case"pointerout":case"pointerover":case"pointerup":p=op}var S=(e&4)!==0,v=!S&&t==="scroll",d=S?u!==null?u+"Capture":null:u;S=[];for(var x=c,y;x!==null;){y=x;var M=y.stateNode;if(y.tag===5&&M!==null&&(y=M,d!==null&&(M=ka(x,d),M!=null&&S.push(Ga(x,M,y)))),v)break;x=x.return}0<S.length&&(u=new p(u,g,null,n,h),f.push({event:u,listeners:S}))}}if(!(e&7)){e:{if(u=t==="mouseover"||t==="pointerover",p=t==="mouseout"||t==="pointerout",u&&n!==zu&&(g=n.relatedTarget||n.fromElement)&&(Pr(g)||g[Ui]))break e;if((p||u)&&(u=h.window===h?h:(u=h.ownerDocument)?u.defaultView||u.parentWindow:window,p?(g=n.relatedTarget||n.toElement,p=c,g=g?Pr(g):null,g!==null&&(v=qr(g),g!==v||g.tag!==5&&g.tag!==6)&&(g=null)):(p=null,g=c),p!==g)){if(S=sp,M="onMouseLeave",d="onMouseEnter",x="mouse",(t==="pointerout"||t==="pointerover")&&(S=op,M="onPointerLeave",d="onPointerEnter",x="pointer"),v=p==null?u:_s(p),y=g==null?u:_s(g),u=new S(M,x+"leave",p,n,h),u.target=v,u.relatedTarget=y,M=null,Pr(h)===c&&(S=new S(d,x+"enter",g,n,h),S.target=y,S.relatedTarget=v,M=S),v=M,p&&g)t:{for(S=p,d=g,x=0,y=S;y;y=Qr(y))x++;for(y=0,M=d;M;M=Qr(M))y++;for(;0<x-y;)S=Qr(S),x--;for(;0<y-x;)d=Qr(d),y--;for(;x--;){if(S===d||d!==null&&S===d.alternate)break t;S=Qr(S),d=Qr(d)}S=null}else S=null;p!==null&&vp(f,u,p,S,!1),g!==null&&v!==null&&vp(f,v,g,S,!0)}}e:{if(u=c?_s(c):window,p=u.nodeName&&u.nodeName.toLowerCase(),p==="select"||p==="input"&&u.type==="file")var E=J_;else if(up(u))if(og)E=iy;else{E=ty;var b=ey}else(p=u.nodeName)&&p.toLowerCase()==="input"&&(u.type==="checkbox"||u.type==="radio")&&(E=ny);if(E&&(E=E(t,c))){ag(f,E,n,h);break e}b&&b(t,u,c),t==="focusout"&&(b=u._wrapperState)&&b.controlled&&u.type==="number"&&Uu(u,"number",u.value)}switch(b=c?_s(c):window,t){case"focusin":(up(b)||b.contentEditable==="true")&&(xs=b,$u=c,Ta=null);break;case"focusout":Ta=$u=xs=null;break;case"mousedown":qu=!0;break;case"contextmenu":case"mouseup":case"dragend":qu=!1,mp(f,n,h);break;case"selectionchange":if(ay)break;case"keydown":case"keyup":mp(f,n,h)}var C;if(Df)e:{switch(t){case"compositionstart":var _="onCompositionStart";break e;case"compositionend":_="onCompositionEnd";break e;case"compositionupdate":_="onCompositionUpdate";break e}_=void 0}else gs?rg(t,n)&&(_="onCompositionEnd"):t==="keydown"&&n.keyCode===229&&(_="onCompositionStart");_&&(ig&&n.locale!=="ko"&&(gs||_!=="onCompositionStart"?_==="onCompositionEnd"&&gs&&(C=ng()):(ir=h,Nf="value"in ir?ir.value:ir.textContent,gs=!0)),b=Cl(c,_),0<b.length&&(_=new ap(_,t,null,n,h),f.push({event:_,listeners:b}),C?_.data=C:(C=sg(n),C!==null&&(_.data=C)))),(C=q_?Y_(t,n):K_(t,n))&&(c=Cl(c,"onBeforeInput"),0<c.length&&(h=new ap("onBeforeInput","beforeinput",null,n,h),f.push({event:h,listeners:c}),h.data=C))}xg(f,e)})}function Ga(t,e,n){return{instance:t,listener:e,currentTarget:n}}function Cl(t,e){for(var n=e+"Capture",i=[];t!==null;){var r=t,s=r.stateNode;r.tag===5&&s!==null&&(r=s,s=ka(t,n),s!=null&&i.unshift(Ga(t,s,r)),s=ka(t,e),s!=null&&i.push(Ga(t,s,r))),t=t.return}return i}function Qr(t){if(t===null)return null;do t=t.return;while(t&&t.tag!==5);return t||null}function vp(t,e,n,i,r){for(var s=e._reactName,a=[];n!==null&&n!==i;){var o=n,l=o.alternate,c=o.stateNode;if(l!==null&&l===i)break;o.tag===5&&c!==null&&(o=c,r?(l=ka(n,s),l!=null&&a.unshift(Ga(n,l,o))):r||(l=ka(n,s),l!=null&&a.push(Ga(n,l,o)))),n=n.return}a.length!==0&&t.push({event:e,listeners:a})}var uy=/\r\n?/g,dy=/\u0000|\uFFFD/g;function _p(t){return(typeof t=="string"?t:""+t).replace(uy,`
`).replace(dy,"")}function wo(t,e,n){if(e=_p(e),_p(t)!==e&&n)throw Error(de(425))}function Rl(){}var Yu=null,Ku=null;function Zu(t,e){return t==="textarea"||t==="noscript"||typeof e.children=="string"||typeof e.children=="number"||typeof e.dangerouslySetInnerHTML=="object"&&e.dangerouslySetInnerHTML!==null&&e.dangerouslySetInnerHTML.__html!=null}var Qu=typeof setTimeout=="function"?setTimeout:void 0,fy=typeof clearTimeout=="function"?clearTimeout:void 0,yp=typeof Promise=="function"?Promise:void 0,hy=typeof queueMicrotask=="function"?queueMicrotask:typeof yp<"u"?function(t){return yp.resolve(null).then(t).catch(py)}:Qu;function py(t){setTimeout(function(){throw t})}function Oc(t,e){var n=e,i=0;do{var r=n.nextSibling;if(t.removeChild(n),r&&r.nodeType===8)if(n=r.data,n==="/$"){if(i===0){t.removeChild(r),Ba(e);return}i--}else n!=="$"&&n!=="$?"&&n!=="$!"||i++;n=r}while(n);Ba(e)}function cr(t){for(;t!=null;t=t.nextSibling){var e=t.nodeType;if(e===1||e===3)break;if(e===8){if(e=t.data,e==="$"||e==="$!"||e==="$?")break;if(e==="/$")return null}}return t}function Sp(t){t=t.previousSibling;for(var e=0;t;){if(t.nodeType===8){var n=t.data;if(n==="$"||n==="$!"||n==="$?"){if(e===0)return t;e--}else n==="/$"&&e++}t=t.previousSibling}return null}var Ks=Math.random().toString(36).slice(2),ui="__reactFiber$"+Ks,Wa="__reactProps$"+Ks,Ui="__reactContainer$"+Ks,Ju="__reactEvents$"+Ks,my="__reactListeners$"+Ks,gy="__reactHandles$"+Ks;function Pr(t){var e=t[ui];if(e)return e;for(var n=t.parentNode;n;){if(e=n[Ui]||n[ui]){if(n=e.alternate,e.child!==null||n!==null&&n.child!==null)for(t=Sp(t);t!==null;){if(n=t[ui])return n;t=Sp(t)}return e}t=n,n=t.parentNode}return null}function so(t){return t=t[ui]||t[Ui],!t||t.tag!==5&&t.tag!==6&&t.tag!==13&&t.tag!==3?null:t}function _s(t){if(t.tag===5||t.tag===6)return t.stateNode;throw Error(de(33))}function rc(t){return t[Wa]||null}var ed=[],ys=-1;function vr(t){return{current:t}}function yt(t){0>ys||(t.current=ed[ys],ed[ys]=null,ys--)}function xt(t,e){ys++,ed[ys]=t.current,t.current=e}var mr={},tn=vr(mr),hn=vr(!1),Or=mr;function Fs(t,e){var n=t.type.contextTypes;if(!n)return mr;var i=t.stateNode;if(i&&i.__reactInternalMemoizedUnmaskedChildContext===e)return i.__reactInternalMemoizedMaskedChildContext;var r={},s;for(s in n)r[s]=e[s];return i&&(t=t.stateNode,t.__reactInternalMemoizedUnmaskedChildContext=e,t.__reactInternalMemoizedMaskedChildContext=r),r}function pn(t){return t=t.childContextTypes,t!=null}function Nl(){yt(hn),yt(tn)}function Mp(t,e,n){if(tn.current!==mr)throw Error(de(168));xt(tn,e),xt(hn,n)}function _g(t,e,n){var i=t.stateNode;if(e=e.childContextTypes,typeof i.getChildContext!="function")return n;i=i.getChildContext();for(var r in i)if(!(r in e))throw Error(de(108,e_(t)||"Unknown",r));return Et({},n,i)}function Pl(t){return t=(t=t.stateNode)&&t.__reactInternalMemoizedMergedChildContext||mr,Or=tn.current,xt(tn,t),xt(hn,hn.current),!0}function wp(t,e,n){var i=t.stateNode;if(!i)throw Error(de(169));n?(t=_g(t,e,Or),i.__reactInternalMemoizedMergedChildContext=t,yt(hn),yt(tn),xt(tn,t)):yt(hn),xt(hn,n)}var Ai=null,sc=!1,Bc=!1;function yg(t){Ai===null?Ai=[t]:Ai.push(t)}function xy(t){sc=!0,yg(t)}function _r(){if(!Bc&&Ai!==null){Bc=!0;var t=0,e=ft;try{var n=Ai;for(ft=1;t<n.length;t++){var i=n[t];do i=i(!0);while(i!==null)}Ai=null,sc=!1}catch(r){throw Ai!==null&&(Ai=Ai.slice(t+1)),j0(Tf,_r),r}finally{ft=e,Bc=!1}}return null}var Ss=[],Ms=0,Ll=null,Dl=0,In=[],Un=0,Br=null,Ci=1,Ri="";function br(t,e){Ss[Ms++]=Dl,Ss[Ms++]=Ll,Ll=t,Dl=e}function Sg(t,e,n){In[Un++]=Ci,In[Un++]=Ri,In[Un++]=Br,Br=t;var i=Ci;t=Ri;var r=32-Jn(i)-1;i&=~(1<<r),n+=1;var s=32-Jn(e)+r;if(30<s){var a=r-r%5;s=(i&(1<<a)-1).toString(32),i>>=a,r-=a,Ci=1<<32-Jn(e)+r|n<<r|i,Ri=s+t}else Ci=1<<s|n<<r|i,Ri=t}function Uf(t){t.return!==null&&(br(t,1),Sg(t,1,0))}function kf(t){for(;t===Ll;)Ll=Ss[--Ms],Ss[Ms]=null,Dl=Ss[--Ms],Ss[Ms]=null;for(;t===Br;)Br=In[--Un],In[Un]=null,Ri=In[--Un],In[Un]=null,Ci=In[--Un],In[Un]=null}var En=null,wn=null,St=!1,Yn=null;function Mg(t,e){var n=On(5,null,null,0);n.elementType="DELETED",n.stateNode=e,n.return=t,e=t.deletions,e===null?(t.deletions=[n],t.flags|=16):e.push(n)}function Ep(t,e){switch(t.tag){case 5:var n=t.type;return e=e.nodeType!==1||n.toLowerCase()!==e.nodeName.toLowerCase()?null:e,e!==null?(t.stateNode=e,En=t,wn=cr(e.firstChild),!0):!1;case 6:return e=t.pendingProps===""||e.nodeType!==3?null:e,e!==null?(t.stateNode=e,En=t,wn=null,!0):!1;case 13:return e=e.nodeType!==8?null:e,e!==null?(n=Br!==null?{id:Ci,overflow:Ri}:null,t.memoizedState={dehydrated:e,treeContext:n,retryLane:1073741824},n=On(18,null,null,0),n.stateNode=e,n.return=t,t.child=n,En=t,wn=null,!0):!1;default:return!1}}function td(t){return(t.mode&1)!==0&&(t.flags&128)===0}function nd(t){if(St){var e=wn;if(e){var n=e;if(!Ep(t,e)){if(td(t))throw Error(de(418));e=cr(n.nextSibling);var i=En;e&&Ep(t,e)?Mg(i,n):(t.flags=t.flags&-4097|2,St=!1,En=t)}}else{if(td(t))throw Error(de(418));t.flags=t.flags&-4097|2,St=!1,En=t}}}function bp(t){for(t=t.return;t!==null&&t.tag!==5&&t.tag!==3&&t.tag!==13;)t=t.return;En=t}function Eo(t){if(t!==En)return!1;if(!St)return bp(t),St=!0,!1;var e;if((e=t.tag!==3)&&!(e=t.tag!==5)&&(e=t.type,e=e!=="head"&&e!=="body"&&!Zu(t.type,t.memoizedProps)),e&&(e=wn)){if(td(t))throw wg(),Error(de(418));for(;e;)Mg(t,e),e=cr(e.nextSibling)}if(bp(t),t.tag===13){if(t=t.memoizedState,t=t!==null?t.dehydrated:null,!t)throw Error(de(317));e:{for(t=t.nextSibling,e=0;t;){if(t.nodeType===8){var n=t.data;if(n==="/$"){if(e===0){wn=cr(t.nextSibling);break e}e--}else n!=="$"&&n!=="$!"&&n!=="$?"||e++}t=t.nextSibling}wn=null}}else wn=En?cr(t.stateNode.nextSibling):null;return!0}function wg(){for(var t=wn;t;)t=cr(t.nextSibling)}function Os(){wn=En=null,St=!1}function Ff(t){Yn===null?Yn=[t]:Yn.push(t)}var vy=zi.ReactCurrentBatchConfig;function sa(t,e,n){if(t=n.ref,t!==null&&typeof t!="function"&&typeof t!="object"){if(n._owner){if(n=n._owner,n){if(n.tag!==1)throw Error(de(309));var i=n.stateNode}if(!i)throw Error(de(147,t));var r=i,s=""+t;return e!==null&&e.ref!==null&&typeof e.ref=="function"&&e.ref._stringRef===s?e.ref:(e=function(a){var o=r.refs;a===null?delete o[s]:o[s]=a},e._stringRef=s,e)}if(typeof t!="string")throw Error(de(284));if(!n._owner)throw Error(de(290,t))}return t}function bo(t,e){throw t=Object.prototype.toString.call(e),Error(de(31,t==="[object Object]"?"object with keys {"+Object.keys(e).join(", ")+"}":t))}function Tp(t){var e=t._init;return e(t._payload)}function Eg(t){function e(d,x){if(t){var y=d.deletions;y===null?(d.deletions=[x],d.flags|=16):y.push(x)}}function n(d,x){if(!t)return null;for(;x!==null;)e(d,x),x=x.sibling;return null}function i(d,x){for(d=new Map;x!==null;)x.key!==null?d.set(x.key,x):d.set(x.index,x),x=x.sibling;return d}function r(d,x){return d=hr(d,x),d.index=0,d.sibling=null,d}function s(d,x,y){return d.index=y,t?(y=d.alternate,y!==null?(y=y.index,y<x?(d.flags|=2,x):y):(d.flags|=2,x)):(d.flags|=1048576,x)}function a(d){return t&&d.alternate===null&&(d.flags|=2),d}function o(d,x,y,M){return x===null||x.tag!==6?(x=Xc(y,d.mode,M),x.return=d,x):(x=r(x,y),x.return=d,x)}function l(d,x,y,M){var E=y.type;return E===ms?h(d,x,y.props.children,M,y.key):x!==null&&(x.elementType===E||typeof E=="object"&&E!==null&&E.$$typeof===Zi&&Tp(E)===x.type)?(M=r(x,y.props),M.ref=sa(d,x,y),M.return=d,M):(M=hl(y.type,y.key,y.props,null,d.mode,M),M.ref=sa(d,x,y),M.return=d,M)}function c(d,x,y,M){return x===null||x.tag!==4||x.stateNode.containerInfo!==y.containerInfo||x.stateNode.implementation!==y.implementation?(x=$c(y,d.mode,M),x.return=d,x):(x=r(x,y.children||[]),x.return=d,x)}function h(d,x,y,M,E){return x===null||x.tag!==7?(x=Fr(y,d.mode,M,E),x.return=d,x):(x=r(x,y),x.return=d,x)}function f(d,x,y){if(typeof x=="string"&&x!==""||typeof x=="number")return x=Xc(""+x,d.mode,y),x.return=d,x;if(typeof x=="object"&&x!==null){switch(x.$$typeof){case po:return y=hl(x.type,x.key,x.props,null,d.mode,y),y.ref=sa(d,null,x),y.return=d,y;case ps:return x=$c(x,d.mode,y),x.return=d,x;case Zi:var M=x._init;return f(d,M(x._payload),y)}if(xa(x)||ea(x))return x=Fr(x,d.mode,y,null),x.return=d,x;bo(d,x)}return null}function u(d,x,y,M){var E=x!==null?x.key:null;if(typeof y=="string"&&y!==""||typeof y=="number")return E!==null?null:o(d,x,""+y,M);if(typeof y=="object"&&y!==null){switch(y.$$typeof){case po:return y.key===E?l(d,x,y,M):null;case ps:return y.key===E?c(d,x,y,M):null;case Zi:return E=y._init,u(d,x,E(y._payload),M)}if(xa(y)||ea(y))return E!==null?null:h(d,x,y,M,null);bo(d,y)}return null}function p(d,x,y,M,E){if(typeof M=="string"&&M!==""||typeof M=="number")return d=d.get(y)||null,o(x,d,""+M,E);if(typeof M=="object"&&M!==null){switch(M.$$typeof){case po:return d=d.get(M.key===null?y:M.key)||null,l(x,d,M,E);case ps:return d=d.get(M.key===null?y:M.key)||null,c(x,d,M,E);case Zi:var b=M._init;return p(d,x,y,b(M._payload),E)}if(xa(M)||ea(M))return d=d.get(y)||null,h(x,d,M,E,null);bo(x,M)}return null}function g(d,x,y,M){for(var E=null,b=null,C=x,_=x=0,R=null;C!==null&&_<y.length;_++){C.index>_?(R=C,C=null):R=C.sibling;var L=u(d,C,y[_],M);if(L===null){C===null&&(C=R);break}t&&C&&L.alternate===null&&e(d,C),x=s(L,x,_),b===null?E=L:b.sibling=L,b=L,C=R}if(_===y.length)return n(d,C),St&&br(d,_),E;if(C===null){for(;_<y.length;_++)C=f(d,y[_],M),C!==null&&(x=s(C,x,_),b===null?E=C:b.sibling=C,b=C);return St&&br(d,_),E}for(C=i(d,C);_<y.length;_++)R=p(C,d,_,y[_],M),R!==null&&(t&&R.alternate!==null&&C.delete(R.key===null?_:R.key),x=s(R,x,_),b===null?E=R:b.sibling=R,b=R);return t&&C.forEach(function(T){return e(d,T)}),St&&br(d,_),E}function S(d,x,y,M){var E=ea(y);if(typeof E!="function")throw Error(de(150));if(y=E.call(y),y==null)throw Error(de(151));for(var b=E=null,C=x,_=x=0,R=null,L=y.next();C!==null&&!L.done;_++,L=y.next()){C.index>_?(R=C,C=null):R=C.sibling;var T=u(d,C,L.value,M);if(T===null){C===null&&(C=R);break}t&&C&&T.alternate===null&&e(d,C),x=s(T,x,_),b===null?E=T:b.sibling=T,b=T,C=R}if(L.done)return n(d,C),St&&br(d,_),E;if(C===null){for(;!L.done;_++,L=y.next())L=f(d,L.value,M),L!==null&&(x=s(L,x,_),b===null?E=L:b.sibling=L,b=L);return St&&br(d,_),E}for(C=i(d,C);!L.done;_++,L=y.next())L=p(C,d,_,L.value,M),L!==null&&(t&&L.alternate!==null&&C.delete(L.key===null?_:L.key),x=s(L,x,_),b===null?E=L:b.sibling=L,b=L);return t&&C.forEach(function(D){return e(d,D)}),St&&br(d,_),E}function v(d,x,y,M){if(typeof y=="object"&&y!==null&&y.type===ms&&y.key===null&&(y=y.props.children),typeof y=="object"&&y!==null){switch(y.$$typeof){case po:e:{for(var E=y.key,b=x;b!==null;){if(b.key===E){if(E=y.type,E===ms){if(b.tag===7){n(d,b.sibling),x=r(b,y.props.children),x.return=d,d=x;break e}}else if(b.elementType===E||typeof E=="object"&&E!==null&&E.$$typeof===Zi&&Tp(E)===b.type){n(d,b.sibling),x=r(b,y.props),x.ref=sa(d,b,y),x.return=d,d=x;break e}n(d,b);break}else e(d,b);b=b.sibling}y.type===ms?(x=Fr(y.props.children,d.mode,M,y.key),x.return=d,d=x):(M=hl(y.type,y.key,y.props,null,d.mode,M),M.ref=sa(d,x,y),M.return=d,d=M)}return a(d);case ps:e:{for(b=y.key;x!==null;){if(x.key===b)if(x.tag===4&&x.stateNode.containerInfo===y.containerInfo&&x.stateNode.implementation===y.implementation){n(d,x.sibling),x=r(x,y.children||[]),x.return=d,d=x;break e}else{n(d,x);break}else e(d,x);x=x.sibling}x=$c(y,d.mode,M),x.return=d,d=x}return a(d);case Zi:return b=y._init,v(d,x,b(y._payload),M)}if(xa(y))return g(d,x,y,M);if(ea(y))return S(d,x,y,M);bo(d,y)}return typeof y=="string"&&y!==""||typeof y=="number"?(y=""+y,x!==null&&x.tag===6?(n(d,x.sibling),x=r(x,y),x.return=d,d=x):(n(d,x),x=Xc(y,d.mode,M),x.return=d,d=x),a(d)):n(d,x)}return v}var Bs=Eg(!0),bg=Eg(!1),Il=vr(null),Ul=null,ws=null,Of=null;function Bf(){Of=ws=Ul=null}function zf(t){var e=Il.current;yt(Il),t._currentValue=e}function id(t,e,n){for(;t!==null;){var i=t.alternate;if((t.childLanes&e)!==e?(t.childLanes|=e,i!==null&&(i.childLanes|=e)):i!==null&&(i.childLanes&e)!==e&&(i.childLanes|=e),t===n)break;t=t.return}}function Ps(t,e){Ul=t,Of=ws=null,t=t.dependencies,t!==null&&t.firstContext!==null&&(t.lanes&e&&(fn=!0),t.firstContext=null)}function Vn(t){var e=t._currentValue;if(Of!==t)if(t={context:t,memoizedValue:e,next:null},ws===null){if(Ul===null)throw Error(de(308));ws=t,Ul.dependencies={lanes:0,firstContext:t}}else ws=ws.next=t;return e}var Lr=null;function Vf(t){Lr===null?Lr=[t]:Lr.push(t)}function Tg(t,e,n,i){var r=e.interleaved;return r===null?(n.next=n,Vf(e)):(n.next=r.next,r.next=n),e.interleaved=n,ki(t,i)}function ki(t,e){t.lanes|=e;var n=t.alternate;for(n!==null&&(n.lanes|=e),n=t,t=t.return;t!==null;)t.childLanes|=e,n=t.alternate,n!==null&&(n.childLanes|=e),n=t,t=t.return;return n.tag===3?n.stateNode:null}var Qi=!1;function Hf(t){t.updateQueue={baseState:t.memoizedState,firstBaseUpdate:null,lastBaseUpdate:null,shared:{pending:null,interleaved:null,lanes:0},effects:null}}function Ag(t,e){t=t.updateQueue,e.updateQueue===t&&(e.updateQueue={baseState:t.baseState,firstBaseUpdate:t.firstBaseUpdate,lastBaseUpdate:t.lastBaseUpdate,shared:t.shared,effects:t.effects})}function Pi(t,e){return{eventTime:t,lane:e,tag:0,payload:null,callback:null,next:null}}function ur(t,e,n){var i=t.updateQueue;if(i===null)return null;if(i=i.shared,ct&2){var r=i.pending;return r===null?e.next=e:(e.next=r.next,r.next=e),i.pending=e,ki(t,n)}return r=i.interleaved,r===null?(e.next=e,Vf(i)):(e.next=r.next,r.next=e),i.interleaved=e,ki(t,n)}function ol(t,e,n){if(e=e.updateQueue,e!==null&&(e=e.shared,(n&4194240)!==0)){var i=e.lanes;i&=t.pendingLanes,n|=i,e.lanes=n,Af(t,n)}}function Ap(t,e){var n=t.updateQueue,i=t.alternate;if(i!==null&&(i=i.updateQueue,n===i)){var r=null,s=null;if(n=n.firstBaseUpdate,n!==null){do{var a={eventTime:n.eventTime,lane:n.lane,tag:n.tag,payload:n.payload,callback:n.callback,next:null};s===null?r=s=a:s=s.next=a,n=n.next}while(n!==null);s===null?r=s=e:s=s.next=e}else r=s=e;n={baseState:i.baseState,firstBaseUpdate:r,lastBaseUpdate:s,shared:i.shared,effects:i.effects},t.updateQueue=n;return}t=n.lastBaseUpdate,t===null?n.firstBaseUpdate=e:t.next=e,n.lastBaseUpdate=e}function kl(t,e,n,i){var r=t.updateQueue;Qi=!1;var s=r.firstBaseUpdate,a=r.lastBaseUpdate,o=r.shared.pending;if(o!==null){r.shared.pending=null;var l=o,c=l.next;l.next=null,a===null?s=c:a.next=c,a=l;var h=t.alternate;h!==null&&(h=h.updateQueue,o=h.lastBaseUpdate,o!==a&&(o===null?h.firstBaseUpdate=c:o.next=c,h.lastBaseUpdate=l))}if(s!==null){var f=r.baseState;a=0,h=c=l=null,o=s;do{var u=o.lane,p=o.eventTime;if((i&u)===u){h!==null&&(h=h.next={eventTime:p,lane:0,tag:o.tag,payload:o.payload,callback:o.callback,next:null});e:{var g=t,S=o;switch(u=e,p=n,S.tag){case 1:if(g=S.payload,typeof g=="function"){f=g.call(p,f,u);break e}f=g;break e;case 3:g.flags=g.flags&-65537|128;case 0:if(g=S.payload,u=typeof g=="function"?g.call(p,f,u):g,u==null)break e;f=Et({},f,u);break e;case 2:Qi=!0}}o.callback!==null&&o.lane!==0&&(t.flags|=64,u=r.effects,u===null?r.effects=[o]:u.push(o))}else p={eventTime:p,lane:u,tag:o.tag,payload:o.payload,callback:o.callback,next:null},h===null?(c=h=p,l=f):h=h.next=p,a|=u;if(o=o.next,o===null){if(o=r.shared.pending,o===null)break;u=o,o=u.next,u.next=null,r.lastBaseUpdate=u,r.shared.pending=null}}while(!0);if(h===null&&(l=f),r.baseState=l,r.firstBaseUpdate=c,r.lastBaseUpdate=h,e=r.shared.interleaved,e!==null){r=e;do a|=r.lane,r=r.next;while(r!==e)}else s===null&&(r.shared.lanes=0);Vr|=a,t.lanes=a,t.memoizedState=f}}function Cp(t,e,n){if(t=e.effects,e.effects=null,t!==null)for(e=0;e<t.length;e++){var i=t[e],r=i.callback;if(r!==null){if(i.callback=null,i=n,typeof r!="function")throw Error(de(191,r));r.call(i)}}}var ao={},mi=vr(ao),ja=vr(ao),Xa=vr(ao);function Dr(t){if(t===ao)throw Error(de(174));return t}function Gf(t,e){switch(xt(Xa,e),xt(ja,t),xt(mi,ao),t=e.nodeType,t){case 9:case 11:e=(e=e.documentElement)?e.namespaceURI:Fu(null,"");break;default:t=t===8?e.parentNode:e,e=t.namespaceURI||null,t=t.tagName,e=Fu(e,t)}yt(mi),xt(mi,e)}function zs(){yt(mi),yt(ja),yt(Xa)}function Cg(t){Dr(Xa.current);var e=Dr(mi.current),n=Fu(e,t.type);e!==n&&(xt(ja,t),xt(mi,n))}function Wf(t){ja.current===t&&(yt(mi),yt(ja))}var Mt=vr(0);function Fl(t){for(var e=t;e!==null;){if(e.tag===13){var n=e.memoizedState;if(n!==null&&(n=n.dehydrated,n===null||n.data==="$?"||n.data==="$!"))return e}else if(e.tag===19&&e.memoizedProps.revealOrder!==void 0){if(e.flags&128)return e}else if(e.child!==null){e.child.return=e,e=e.child;continue}if(e===t)break;for(;e.sibling===null;){if(e.return===null||e.return===t)return null;e=e.return}e.sibling.return=e.return,e=e.sibling}return null}var zc=[];function jf(){for(var t=0;t<zc.length;t++)zc[t]._workInProgressVersionPrimary=null;zc.length=0}var ll=zi.ReactCurrentDispatcher,Vc=zi.ReactCurrentBatchConfig,zr=0,wt=null,Ut=null,zt=null,Ol=!1,Aa=!1,$a=0,_y=0;function qt(){throw Error(de(321))}function Xf(t,e){if(e===null)return!1;for(var n=0;n<e.length&&n<t.length;n++)if(!ti(t[n],e[n]))return!1;return!0}function $f(t,e,n,i,r,s){if(zr=s,wt=e,e.memoizedState=null,e.updateQueue=null,e.lanes=0,ll.current=t===null||t.memoizedState===null?wy:Ey,t=n(i,r),Aa){s=0;do{if(Aa=!1,$a=0,25<=s)throw Error(de(301));s+=1,zt=Ut=null,e.updateQueue=null,ll.current=by,t=n(i,r)}while(Aa)}if(ll.current=Bl,e=Ut!==null&&Ut.next!==null,zr=0,zt=Ut=wt=null,Ol=!1,e)throw Error(de(300));return t}function qf(){var t=$a!==0;return $a=0,t}function li(){var t={memoizedState:null,baseState:null,baseQueue:null,queue:null,next:null};return zt===null?wt.memoizedState=zt=t:zt=zt.next=t,zt}function Hn(){if(Ut===null){var t=wt.alternate;t=t!==null?t.memoizedState:null}else t=Ut.next;var e=zt===null?wt.memoizedState:zt.next;if(e!==null)zt=e,Ut=t;else{if(t===null)throw Error(de(310));Ut=t,t={memoizedState:Ut.memoizedState,baseState:Ut.baseState,baseQueue:Ut.baseQueue,queue:Ut.queue,next:null},zt===null?wt.memoizedState=zt=t:zt=zt.next=t}return zt}function qa(t,e){return typeof e=="function"?e(t):e}function Hc(t){var e=Hn(),n=e.queue;if(n===null)throw Error(de(311));n.lastRenderedReducer=t;var i=Ut,r=i.baseQueue,s=n.pending;if(s!==null){if(r!==null){var a=r.next;r.next=s.next,s.next=a}i.baseQueue=r=s,n.pending=null}if(r!==null){s=r.next,i=i.baseState;var o=a=null,l=null,c=s;do{var h=c.lane;if((zr&h)===h)l!==null&&(l=l.next={lane:0,action:c.action,hasEagerState:c.hasEagerState,eagerState:c.eagerState,next:null}),i=c.hasEagerState?c.eagerState:t(i,c.action);else{var f={lane:h,action:c.action,hasEagerState:c.hasEagerState,eagerState:c.eagerState,next:null};l===null?(o=l=f,a=i):l=l.next=f,wt.lanes|=h,Vr|=h}c=c.next}while(c!==null&&c!==s);l===null?a=i:l.next=o,ti(i,e.memoizedState)||(fn=!0),e.memoizedState=i,e.baseState=a,e.baseQueue=l,n.lastRenderedState=i}if(t=n.interleaved,t!==null){r=t;do s=r.lane,wt.lanes|=s,Vr|=s,r=r.next;while(r!==t)}else r===null&&(n.lanes=0);return[e.memoizedState,n.dispatch]}function Gc(t){var e=Hn(),n=e.queue;if(n===null)throw Error(de(311));n.lastRenderedReducer=t;var i=n.dispatch,r=n.pending,s=e.memoizedState;if(r!==null){n.pending=null;var a=r=r.next;do s=t(s,a.action),a=a.next;while(a!==r);ti(s,e.memoizedState)||(fn=!0),e.memoizedState=s,e.baseQueue===null&&(e.baseState=s),n.lastRenderedState=s}return[s,i]}function Rg(){}function Ng(t,e){var n=wt,i=Hn(),r=e(),s=!ti(i.memoizedState,r);if(s&&(i.memoizedState=r,fn=!0),i=i.queue,Yf(Dg.bind(null,n,i,t),[t]),i.getSnapshot!==e||s||zt!==null&&zt.memoizedState.tag&1){if(n.flags|=2048,Ya(9,Lg.bind(null,n,i,r,e),void 0,null),Vt===null)throw Error(de(349));zr&30||Pg(n,e,r)}return r}function Pg(t,e,n){t.flags|=16384,t={getSnapshot:e,value:n},e=wt.updateQueue,e===null?(e={lastEffect:null,stores:null},wt.updateQueue=e,e.stores=[t]):(n=e.stores,n===null?e.stores=[t]:n.push(t))}function Lg(t,e,n,i){e.value=n,e.getSnapshot=i,Ig(e)&&Ug(t)}function Dg(t,e,n){return n(function(){Ig(e)&&Ug(t)})}function Ig(t){var e=t.getSnapshot;t=t.value;try{var n=e();return!ti(t,n)}catch{return!0}}function Ug(t){var e=ki(t,1);e!==null&&ei(e,t,1,-1)}function Rp(t){var e=li();return typeof t=="function"&&(t=t()),e.memoizedState=e.baseState=t,t={pending:null,interleaved:null,lanes:0,dispatch:null,lastRenderedReducer:qa,lastRenderedState:t},e.queue=t,t=t.dispatch=My.bind(null,wt,t),[e.memoizedState,t]}function Ya(t,e,n,i){return t={tag:t,create:e,destroy:n,deps:i,next:null},e=wt.updateQueue,e===null?(e={lastEffect:null,stores:null},wt.updateQueue=e,e.lastEffect=t.next=t):(n=e.lastEffect,n===null?e.lastEffect=t.next=t:(i=n.next,n.next=t,t.next=i,e.lastEffect=t)),t}function kg(){return Hn().memoizedState}function cl(t,e,n,i){var r=li();wt.flags|=t,r.memoizedState=Ya(1|e,n,void 0,i===void 0?null:i)}function ac(t,e,n,i){var r=Hn();i=i===void 0?null:i;var s=void 0;if(Ut!==null){var a=Ut.memoizedState;if(s=a.destroy,i!==null&&Xf(i,a.deps)){r.memoizedState=Ya(e,n,s,i);return}}wt.flags|=t,r.memoizedState=Ya(1|e,n,s,i)}function Np(t,e){return cl(8390656,8,t,e)}function Yf(t,e){return ac(2048,8,t,e)}function Fg(t,e){return ac(4,2,t,e)}function Og(t,e){return ac(4,4,t,e)}function Bg(t,e){if(typeof e=="function")return t=t(),e(t),function(){e(null)};if(e!=null)return t=t(),e.current=t,function(){e.current=null}}function zg(t,e,n){return n=n!=null?n.concat([t]):null,ac(4,4,Bg.bind(null,e,t),n)}function Kf(){}function Vg(t,e){var n=Hn();e=e===void 0?null:e;var i=n.memoizedState;return i!==null&&e!==null&&Xf(e,i[1])?i[0]:(n.memoizedState=[t,e],t)}function Hg(t,e){var n=Hn();e=e===void 0?null:e;var i=n.memoizedState;return i!==null&&e!==null&&Xf(e,i[1])?i[0]:(t=t(),n.memoizedState=[t,e],t)}function Gg(t,e,n){return zr&21?(ti(n,e)||(n=q0(),wt.lanes|=n,Vr|=n,t.baseState=!0),e):(t.baseState&&(t.baseState=!1,fn=!0),t.memoizedState=n)}function yy(t,e){var n=ft;ft=n!==0&&4>n?n:4,t(!0);var i=Vc.transition;Vc.transition={};try{t(!1),e()}finally{ft=n,Vc.transition=i}}function Wg(){return Hn().memoizedState}function Sy(t,e,n){var i=fr(t);if(n={lane:i,action:n,hasEagerState:!1,eagerState:null,next:null},jg(t))Xg(e,n);else if(n=Tg(t,e,n,i),n!==null){var r=an();ei(n,t,i,r),$g(n,e,i)}}function My(t,e,n){var i=fr(t),r={lane:i,action:n,hasEagerState:!1,eagerState:null,next:null};if(jg(t))Xg(e,r);else{var s=t.alternate;if(t.lanes===0&&(s===null||s.lanes===0)&&(s=e.lastRenderedReducer,s!==null))try{var a=e.lastRenderedState,o=s(a,n);if(r.hasEagerState=!0,r.eagerState=o,ti(o,a)){var l=e.interleaved;l===null?(r.next=r,Vf(e)):(r.next=l.next,l.next=r),e.interleaved=r;return}}catch{}finally{}n=Tg(t,e,r,i),n!==null&&(r=an(),ei(n,t,i,r),$g(n,e,i))}}function jg(t){var e=t.alternate;return t===wt||e!==null&&e===wt}function Xg(t,e){Aa=Ol=!0;var n=t.pending;n===null?e.next=e:(e.next=n.next,n.next=e),t.pending=e}function $g(t,e,n){if(n&4194240){var i=e.lanes;i&=t.pendingLanes,n|=i,e.lanes=n,Af(t,n)}}var Bl={readContext:Vn,useCallback:qt,useContext:qt,useEffect:qt,useImperativeHandle:qt,useInsertionEffect:qt,useLayoutEffect:qt,useMemo:qt,useReducer:qt,useRef:qt,useState:qt,useDebugValue:qt,useDeferredValue:qt,useTransition:qt,useMutableSource:qt,useSyncExternalStore:qt,useId:qt,unstable_isNewReconciler:!1},wy={readContext:Vn,useCallback:function(t,e){return li().memoizedState=[t,e===void 0?null:e],t},useContext:Vn,useEffect:Np,useImperativeHandle:function(t,e,n){return n=n!=null?n.concat([t]):null,cl(4194308,4,Bg.bind(null,e,t),n)},useLayoutEffect:function(t,e){return cl(4194308,4,t,e)},useInsertionEffect:function(t,e){return cl(4,2,t,e)},useMemo:function(t,e){var n=li();return e=e===void 0?null:e,t=t(),n.memoizedState=[t,e],t},useReducer:function(t,e,n){var i=li();return e=n!==void 0?n(e):e,i.memoizedState=i.baseState=e,t={pending:null,interleaved:null,lanes:0,dispatch:null,lastRenderedReducer:t,lastRenderedState:e},i.queue=t,t=t.dispatch=Sy.bind(null,wt,t),[i.memoizedState,t]},useRef:function(t){var e=li();return t={current:t},e.memoizedState=t},useState:Rp,useDebugValue:Kf,useDeferredValue:function(t){return li().memoizedState=t},useTransition:function(){var t=Rp(!1),e=t[0];return t=yy.bind(null,t[1]),li().memoizedState=t,[e,t]},useMutableSource:function(){},useSyncExternalStore:function(t,e,n){var i=wt,r=li();if(St){if(n===void 0)throw Error(de(407));n=n()}else{if(n=e(),Vt===null)throw Error(de(349));zr&30||Pg(i,e,n)}r.memoizedState=n;var s={value:n,getSnapshot:e};return r.queue=s,Np(Dg.bind(null,i,s,t),[t]),i.flags|=2048,Ya(9,Lg.bind(null,i,s,n,e),void 0,null),n},useId:function(){var t=li(),e=Vt.identifierPrefix;if(St){var n=Ri,i=Ci;n=(i&~(1<<32-Jn(i)-1)).toString(32)+n,e=":"+e+"R"+n,n=$a++,0<n&&(e+="H"+n.toString(32)),e+=":"}else n=_y++,e=":"+e+"r"+n.toString(32)+":";return t.memoizedState=e},unstable_isNewReconciler:!1},Ey={readContext:Vn,useCallback:Vg,useContext:Vn,useEffect:Yf,useImperativeHandle:zg,useInsertionEffect:Fg,useLayoutEffect:Og,useMemo:Hg,useReducer:Hc,useRef:kg,useState:function(){return Hc(qa)},useDebugValue:Kf,useDeferredValue:function(t){var e=Hn();return Gg(e,Ut.memoizedState,t)},useTransition:function(){var t=Hc(qa)[0],e=Hn().memoizedState;return[t,e]},useMutableSource:Rg,useSyncExternalStore:Ng,useId:Wg,unstable_isNewReconciler:!1},by={readContext:Vn,useCallback:Vg,useContext:Vn,useEffect:Yf,useImperativeHandle:zg,useInsertionEffect:Fg,useLayoutEffect:Og,useMemo:Hg,useReducer:Gc,useRef:kg,useState:function(){return Gc(qa)},useDebugValue:Kf,useDeferredValue:function(t){var e=Hn();return Ut===null?e.memoizedState=t:Gg(e,Ut.memoizedState,t)},useTransition:function(){var t=Gc(qa)[0],e=Hn().memoizedState;return[t,e]},useMutableSource:Rg,useSyncExternalStore:Ng,useId:Wg,unstable_isNewReconciler:!1};function $n(t,e){if(t&&t.defaultProps){e=Et({},e),t=t.defaultProps;for(var n in t)e[n]===void 0&&(e[n]=t[n]);return e}return e}function rd(t,e,n,i){e=t.memoizedState,n=n(i,e),n=n==null?e:Et({},e,n),t.memoizedState=n,t.lanes===0&&(t.updateQueue.baseState=n)}var oc={isMounted:function(t){return(t=t._reactInternals)?qr(t)===t:!1},enqueueSetState:function(t,e,n){t=t._reactInternals;var i=an(),r=fr(t),s=Pi(i,r);s.payload=e,n!=null&&(s.callback=n),e=ur(t,s,r),e!==null&&(ei(e,t,r,i),ol(e,t,r))},enqueueReplaceState:function(t,e,n){t=t._reactInternals;var i=an(),r=fr(t),s=Pi(i,r);s.tag=1,s.payload=e,n!=null&&(s.callback=n),e=ur(t,s,r),e!==null&&(ei(e,t,r,i),ol(e,t,r))},enqueueForceUpdate:function(t,e){t=t._reactInternals;var n=an(),i=fr(t),r=Pi(n,i);r.tag=2,e!=null&&(r.callback=e),e=ur(t,r,i),e!==null&&(ei(e,t,i,n),ol(e,t,i))}};function Pp(t,e,n,i,r,s,a){return t=t.stateNode,typeof t.shouldComponentUpdate=="function"?t.shouldComponentUpdate(i,s,a):e.prototype&&e.prototype.isPureReactComponent?!Va(n,i)||!Va(r,s):!0}function qg(t,e,n){var i=!1,r=mr,s=e.contextType;return typeof s=="object"&&s!==null?s=Vn(s):(r=pn(e)?Or:tn.current,i=e.contextTypes,s=(i=i!=null)?Fs(t,r):mr),e=new e(n,s),t.memoizedState=e.state!==null&&e.state!==void 0?e.state:null,e.updater=oc,t.stateNode=e,e._reactInternals=t,i&&(t=t.stateNode,t.__reactInternalMemoizedUnmaskedChildContext=r,t.__reactInternalMemoizedMaskedChildContext=s),e}function Lp(t,e,n,i){t=e.state,typeof e.componentWillReceiveProps=="function"&&e.componentWillReceiveProps(n,i),typeof e.UNSAFE_componentWillReceiveProps=="function"&&e.UNSAFE_componentWillReceiveProps(n,i),e.state!==t&&oc.enqueueReplaceState(e,e.state,null)}function sd(t,e,n,i){var r=t.stateNode;r.props=n,r.state=t.memoizedState,r.refs={},Hf(t);var s=e.contextType;typeof s=="object"&&s!==null?r.context=Vn(s):(s=pn(e)?Or:tn.current,r.context=Fs(t,s)),r.state=t.memoizedState,s=e.getDerivedStateFromProps,typeof s=="function"&&(rd(t,e,s,n),r.state=t.memoizedState),typeof e.getDerivedStateFromProps=="function"||typeof r.getSnapshotBeforeUpdate=="function"||typeof r.UNSAFE_componentWillMount!="function"&&typeof r.componentWillMount!="function"||(e=r.state,typeof r.componentWillMount=="function"&&r.componentWillMount(),typeof r.UNSAFE_componentWillMount=="function"&&r.UNSAFE_componentWillMount(),e!==r.state&&oc.enqueueReplaceState(r,r.state,null),kl(t,n,r,i),r.state=t.memoizedState),typeof r.componentDidMount=="function"&&(t.flags|=4194308)}function Vs(t,e){try{var n="",i=e;do n+=Jv(i),i=i.return;while(i);var r=n}catch(s){r=`
Error generating stack: `+s.message+`
`+s.stack}return{value:t,source:e,stack:r,digest:null}}function Wc(t,e,n){return{value:t,source:null,stack:n??null,digest:e??null}}function ad(t,e){try{console.error(e.value)}catch(n){setTimeout(function(){throw n})}}var Ty=typeof WeakMap=="function"?WeakMap:Map;function Yg(t,e,n){n=Pi(-1,n),n.tag=3,n.payload={element:null};var i=e.value;return n.callback=function(){Vl||(Vl=!0,gd=i),ad(t,e)},n}function Kg(t,e,n){n=Pi(-1,n),n.tag=3;var i=t.type.getDerivedStateFromError;if(typeof i=="function"){var r=e.value;n.payload=function(){return i(r)},n.callback=function(){ad(t,e)}}var s=t.stateNode;return s!==null&&typeof s.componentDidCatch=="function"&&(n.callback=function(){ad(t,e),typeof i!="function"&&(dr===null?dr=new Set([this]):dr.add(this));var a=e.stack;this.componentDidCatch(e.value,{componentStack:a!==null?a:""})}),n}function Dp(t,e,n){var i=t.pingCache;if(i===null){i=t.pingCache=new Ty;var r=new Set;i.set(e,r)}else r=i.get(e),r===void 0&&(r=new Set,i.set(e,r));r.has(n)||(r.add(n),t=zy.bind(null,t,e,n),e.then(t,t))}function Ip(t){do{var e;if((e=t.tag===13)&&(e=t.memoizedState,e=e!==null?e.dehydrated!==null:!0),e)return t;t=t.return}while(t!==null);return null}function Up(t,e,n,i,r){return t.mode&1?(t.flags|=65536,t.lanes=r,t):(t===e?t.flags|=65536:(t.flags|=128,n.flags|=131072,n.flags&=-52805,n.tag===1&&(n.alternate===null?n.tag=17:(e=Pi(-1,1),e.tag=2,ur(n,e,1))),n.lanes|=1),t)}var Ay=zi.ReactCurrentOwner,fn=!1;function sn(t,e,n,i){e.child=t===null?bg(e,null,n,i):Bs(e,t.child,n,i)}function kp(t,e,n,i,r){n=n.render;var s=e.ref;return Ps(e,r),i=$f(t,e,n,i,s,r),n=qf(),t!==null&&!fn?(e.updateQueue=t.updateQueue,e.flags&=-2053,t.lanes&=~r,Fi(t,e,r)):(St&&n&&Uf(e),e.flags|=1,sn(t,e,i,r),e.child)}function Fp(t,e,n,i,r){if(t===null){var s=n.type;return typeof s=="function"&&!rh(s)&&s.defaultProps===void 0&&n.compare===null&&n.defaultProps===void 0?(e.tag=15,e.type=s,Zg(t,e,s,i,r)):(t=hl(n.type,null,i,e,e.mode,r),t.ref=e.ref,t.return=e,e.child=t)}if(s=t.child,!(t.lanes&r)){var a=s.memoizedProps;if(n=n.compare,n=n!==null?n:Va,n(a,i)&&t.ref===e.ref)return Fi(t,e,r)}return e.flags|=1,t=hr(s,i),t.ref=e.ref,t.return=e,e.child=t}function Zg(t,e,n,i,r){if(t!==null){var s=t.memoizedProps;if(Va(s,i)&&t.ref===e.ref)if(fn=!1,e.pendingProps=i=s,(t.lanes&r)!==0)t.flags&131072&&(fn=!0);else return e.lanes=t.lanes,Fi(t,e,r)}return od(t,e,n,i,r)}function Qg(t,e,n){var i=e.pendingProps,r=i.children,s=t!==null?t.memoizedState:null;if(i.mode==="hidden")if(!(e.mode&1))e.memoizedState={baseLanes:0,cachePool:null,transitions:null},xt(bs,Mn),Mn|=n;else{if(!(n&1073741824))return t=s!==null?s.baseLanes|n:n,e.lanes=e.childLanes=1073741824,e.memoizedState={baseLanes:t,cachePool:null,transitions:null},e.updateQueue=null,xt(bs,Mn),Mn|=t,null;e.memoizedState={baseLanes:0,cachePool:null,transitions:null},i=s!==null?s.baseLanes:n,xt(bs,Mn),Mn|=i}else s!==null?(i=s.baseLanes|n,e.memoizedState=null):i=n,xt(bs,Mn),Mn|=i;return sn(t,e,r,n),e.child}function Jg(t,e){var n=e.ref;(t===null&&n!==null||t!==null&&t.ref!==n)&&(e.flags|=512,e.flags|=2097152)}function od(t,e,n,i,r){var s=pn(n)?Or:tn.current;return s=Fs(e,s),Ps(e,r),n=$f(t,e,n,i,s,r),i=qf(),t!==null&&!fn?(e.updateQueue=t.updateQueue,e.flags&=-2053,t.lanes&=~r,Fi(t,e,r)):(St&&i&&Uf(e),e.flags|=1,sn(t,e,n,r),e.child)}function Op(t,e,n,i,r){if(pn(n)){var s=!0;Pl(e)}else s=!1;if(Ps(e,r),e.stateNode===null)ul(t,e),qg(e,n,i),sd(e,n,i,r),i=!0;else if(t===null){var a=e.stateNode,o=e.memoizedProps;a.props=o;var l=a.context,c=n.contextType;typeof c=="object"&&c!==null?c=Vn(c):(c=pn(n)?Or:tn.current,c=Fs(e,c));var h=n.getDerivedStateFromProps,f=typeof h=="function"||typeof a.getSnapshotBeforeUpdate=="function";f||typeof a.UNSAFE_componentWillReceiveProps!="function"&&typeof a.componentWillReceiveProps!="function"||(o!==i||l!==c)&&Lp(e,a,i,c),Qi=!1;var u=e.memoizedState;a.state=u,kl(e,i,a,r),l=e.memoizedState,o!==i||u!==l||hn.current||Qi?(typeof h=="function"&&(rd(e,n,h,i),l=e.memoizedState),(o=Qi||Pp(e,n,o,i,u,l,c))?(f||typeof a.UNSAFE_componentWillMount!="function"&&typeof a.componentWillMount!="function"||(typeof a.componentWillMount=="function"&&a.componentWillMount(),typeof a.UNSAFE_componentWillMount=="function"&&a.UNSAFE_componentWillMount()),typeof a.componentDidMount=="function"&&(e.flags|=4194308)):(typeof a.componentDidMount=="function"&&(e.flags|=4194308),e.memoizedProps=i,e.memoizedState=l),a.props=i,a.state=l,a.context=c,i=o):(typeof a.componentDidMount=="function"&&(e.flags|=4194308),i=!1)}else{a=e.stateNode,Ag(t,e),o=e.memoizedProps,c=e.type===e.elementType?o:$n(e.type,o),a.props=c,f=e.pendingProps,u=a.context,l=n.contextType,typeof l=="object"&&l!==null?l=Vn(l):(l=pn(n)?Or:tn.current,l=Fs(e,l));var p=n.getDerivedStateFromProps;(h=typeof p=="function"||typeof a.getSnapshotBeforeUpdate=="function")||typeof a.UNSAFE_componentWillReceiveProps!="function"&&typeof a.componentWillReceiveProps!="function"||(o!==f||u!==l)&&Lp(e,a,i,l),Qi=!1,u=e.memoizedState,a.state=u,kl(e,i,a,r);var g=e.memoizedState;o!==f||u!==g||hn.current||Qi?(typeof p=="function"&&(rd(e,n,p,i),g=e.memoizedState),(c=Qi||Pp(e,n,c,i,u,g,l)||!1)?(h||typeof a.UNSAFE_componentWillUpdate!="function"&&typeof a.componentWillUpdate!="function"||(typeof a.componentWillUpdate=="function"&&a.componentWillUpdate(i,g,l),typeof a.UNSAFE_componentWillUpdate=="function"&&a.UNSAFE_componentWillUpdate(i,g,l)),typeof a.componentDidUpdate=="function"&&(e.flags|=4),typeof a.getSnapshotBeforeUpdate=="function"&&(e.flags|=1024)):(typeof a.componentDidUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=4),typeof a.getSnapshotBeforeUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=1024),e.memoizedProps=i,e.memoizedState=g),a.props=i,a.state=g,a.context=l,i=c):(typeof a.componentDidUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=4),typeof a.getSnapshotBeforeUpdate!="function"||o===t.memoizedProps&&u===t.memoizedState||(e.flags|=1024),i=!1)}return ld(t,e,n,i,s,r)}function ld(t,e,n,i,r,s){Jg(t,e);var a=(e.flags&128)!==0;if(!i&&!a)return r&&wp(e,n,!1),Fi(t,e,s);i=e.stateNode,Ay.current=e;var o=a&&typeof n.getDerivedStateFromError!="function"?null:i.render();return e.flags|=1,t!==null&&a?(e.child=Bs(e,t.child,null,s),e.child=Bs(e,null,o,s)):sn(t,e,o,s),e.memoizedState=i.state,r&&wp(e,n,!0),e.child}function ex(t){var e=t.stateNode;e.pendingContext?Mp(t,e.pendingContext,e.pendingContext!==e.context):e.context&&Mp(t,e.context,!1),Gf(t,e.containerInfo)}function Bp(t,e,n,i,r){return Os(),Ff(r),e.flags|=256,sn(t,e,n,i),e.child}var cd={dehydrated:null,treeContext:null,retryLane:0};function ud(t){return{baseLanes:t,cachePool:null,transitions:null}}function tx(t,e,n){var i=e.pendingProps,r=Mt.current,s=!1,a=(e.flags&128)!==0,o;if((o=a)||(o=t!==null&&t.memoizedState===null?!1:(r&2)!==0),o?(s=!0,e.flags&=-129):(t===null||t.memoizedState!==null)&&(r|=1),xt(Mt,r&1),t===null)return nd(e),t=e.memoizedState,t!==null&&(t=t.dehydrated,t!==null)?(e.mode&1?t.data==="$!"?e.lanes=8:e.lanes=1073741824:e.lanes=1,null):(a=i.children,t=i.fallback,s?(i=e.mode,s=e.child,a={mode:"hidden",children:a},!(i&1)&&s!==null?(s.childLanes=0,s.pendingProps=a):s=uc(a,i,0,null),t=Fr(t,i,n,null),s.return=e,t.return=e,s.sibling=t,e.child=s,e.child.memoizedState=ud(n),e.memoizedState=cd,t):Zf(e,a));if(r=t.memoizedState,r!==null&&(o=r.dehydrated,o!==null))return Cy(t,e,a,i,o,r,n);if(s){s=i.fallback,a=e.mode,r=t.child,o=r.sibling;var l={mode:"hidden",children:i.children};return!(a&1)&&e.child!==r?(i=e.child,i.childLanes=0,i.pendingProps=l,e.deletions=null):(i=hr(r,l),i.subtreeFlags=r.subtreeFlags&14680064),o!==null?s=hr(o,s):(s=Fr(s,a,n,null),s.flags|=2),s.return=e,i.return=e,i.sibling=s,e.child=i,i=s,s=e.child,a=t.child.memoizedState,a=a===null?ud(n):{baseLanes:a.baseLanes|n,cachePool:null,transitions:a.transitions},s.memoizedState=a,s.childLanes=t.childLanes&~n,e.memoizedState=cd,i}return s=t.child,t=s.sibling,i=hr(s,{mode:"visible",children:i.children}),!(e.mode&1)&&(i.lanes=n),i.return=e,i.sibling=null,t!==null&&(n=e.deletions,n===null?(e.deletions=[t],e.flags|=16):n.push(t)),e.child=i,e.memoizedState=null,i}function Zf(t,e){return e=uc({mode:"visible",children:e},t.mode,0,null),e.return=t,t.child=e}function To(t,e,n,i){return i!==null&&Ff(i),Bs(e,t.child,null,n),t=Zf(e,e.pendingProps.children),t.flags|=2,e.memoizedState=null,t}function Cy(t,e,n,i,r,s,a){if(n)return e.flags&256?(e.flags&=-257,i=Wc(Error(de(422))),To(t,e,a,i)):e.memoizedState!==null?(e.child=t.child,e.flags|=128,null):(s=i.fallback,r=e.mode,i=uc({mode:"visible",children:i.children},r,0,null),s=Fr(s,r,a,null),s.flags|=2,i.return=e,s.return=e,i.sibling=s,e.child=i,e.mode&1&&Bs(e,t.child,null,a),e.child.memoizedState=ud(a),e.memoizedState=cd,s);if(!(e.mode&1))return To(t,e,a,null);if(r.data==="$!"){if(i=r.nextSibling&&r.nextSibling.dataset,i)var o=i.dgst;return i=o,s=Error(de(419)),i=Wc(s,i,void 0),To(t,e,a,i)}if(o=(a&t.childLanes)!==0,fn||o){if(i=Vt,i!==null){switch(a&-a){case 4:r=2;break;case 16:r=8;break;case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:r=32;break;case 536870912:r=268435456;break;default:r=0}r=r&(i.suspendedLanes|a)?0:r,r!==0&&r!==s.retryLane&&(s.retryLane=r,ki(t,r),ei(i,t,r,-1))}return ih(),i=Wc(Error(de(421))),To(t,e,a,i)}return r.data==="$?"?(e.flags|=128,e.child=t.child,e=Vy.bind(null,t),r._reactRetry=e,null):(t=s.treeContext,wn=cr(r.nextSibling),En=e,St=!0,Yn=null,t!==null&&(In[Un++]=Ci,In[Un++]=Ri,In[Un++]=Br,Ci=t.id,Ri=t.overflow,Br=e),e=Zf(e,i.children),e.flags|=4096,e)}function zp(t,e,n){t.lanes|=e;var i=t.alternate;i!==null&&(i.lanes|=e),id(t.return,e,n)}function jc(t,e,n,i,r){var s=t.memoizedState;s===null?t.memoizedState={isBackwards:e,rendering:null,renderingStartTime:0,last:i,tail:n,tailMode:r}:(s.isBackwards=e,s.rendering=null,s.renderingStartTime=0,s.last=i,s.tail=n,s.tailMode=r)}function nx(t,e,n){var i=e.pendingProps,r=i.revealOrder,s=i.tail;if(sn(t,e,i.children,n),i=Mt.current,i&2)i=i&1|2,e.flags|=128;else{if(t!==null&&t.flags&128)e:for(t=e.child;t!==null;){if(t.tag===13)t.memoizedState!==null&&zp(t,n,e);else if(t.tag===19)zp(t,n,e);else if(t.child!==null){t.child.return=t,t=t.child;continue}if(t===e)break e;for(;t.sibling===null;){if(t.return===null||t.return===e)break e;t=t.return}t.sibling.return=t.return,t=t.sibling}i&=1}if(xt(Mt,i),!(e.mode&1))e.memoizedState=null;else switch(r){case"forwards":for(n=e.child,r=null;n!==null;)t=n.alternate,t!==null&&Fl(t)===null&&(r=n),n=n.sibling;n=r,n===null?(r=e.child,e.child=null):(r=n.sibling,n.sibling=null),jc(e,!1,r,n,s);break;case"backwards":for(n=null,r=e.child,e.child=null;r!==null;){if(t=r.alternate,t!==null&&Fl(t)===null){e.child=r;break}t=r.sibling,r.sibling=n,n=r,r=t}jc(e,!0,n,null,s);break;case"together":jc(e,!1,null,null,void 0);break;default:e.memoizedState=null}return e.child}function ul(t,e){!(e.mode&1)&&t!==null&&(t.alternate=null,e.alternate=null,e.flags|=2)}function Fi(t,e,n){if(t!==null&&(e.dependencies=t.dependencies),Vr|=e.lanes,!(n&e.childLanes))return null;if(t!==null&&e.child!==t.child)throw Error(de(153));if(e.child!==null){for(t=e.child,n=hr(t,t.pendingProps),e.child=n,n.return=e;t.sibling!==null;)t=t.sibling,n=n.sibling=hr(t,t.pendingProps),n.return=e;n.sibling=null}return e.child}function Ry(t,e,n){switch(e.tag){case 3:ex(e),Os();break;case 5:Cg(e);break;case 1:pn(e.type)&&Pl(e);break;case 4:Gf(e,e.stateNode.containerInfo);break;case 10:var i=e.type._context,r=e.memoizedProps.value;xt(Il,i._currentValue),i._currentValue=r;break;case 13:if(i=e.memoizedState,i!==null)return i.dehydrated!==null?(xt(Mt,Mt.current&1),e.flags|=128,null):n&e.child.childLanes?tx(t,e,n):(xt(Mt,Mt.current&1),t=Fi(t,e,n),t!==null?t.sibling:null);xt(Mt,Mt.current&1);break;case 19:if(i=(n&e.childLanes)!==0,t.flags&128){if(i)return nx(t,e,n);e.flags|=128}if(r=e.memoizedState,r!==null&&(r.rendering=null,r.tail=null,r.lastEffect=null),xt(Mt,Mt.current),i)break;return null;case 22:case 23:return e.lanes=0,Qg(t,e,n)}return Fi(t,e,n)}var ix,dd,rx,sx;ix=function(t,e){for(var n=e.child;n!==null;){if(n.tag===5||n.tag===6)t.appendChild(n.stateNode);else if(n.tag!==4&&n.child!==null){n.child.return=n,n=n.child;continue}if(n===e)break;for(;n.sibling===null;){if(n.return===null||n.return===e)return;n=n.return}n.sibling.return=n.return,n=n.sibling}};dd=function(){};rx=function(t,e,n,i){var r=t.memoizedProps;if(r!==i){t=e.stateNode,Dr(mi.current);var s=null;switch(n){case"input":r=Du(t,r),i=Du(t,i),s=[];break;case"select":r=Et({},r,{value:void 0}),i=Et({},i,{value:void 0}),s=[];break;case"textarea":r=ku(t,r),i=ku(t,i),s=[];break;default:typeof r.onClick!="function"&&typeof i.onClick=="function"&&(t.onclick=Rl)}Ou(n,i);var a;n=null;for(c in r)if(!i.hasOwnProperty(c)&&r.hasOwnProperty(c)&&r[c]!=null)if(c==="style"){var o=r[c];for(a in o)o.hasOwnProperty(a)&&(n||(n={}),n[a]="")}else c!=="dangerouslySetInnerHTML"&&c!=="children"&&c!=="suppressContentEditableWarning"&&c!=="suppressHydrationWarning"&&c!=="autoFocus"&&(Ia.hasOwnProperty(c)?s||(s=[]):(s=s||[]).push(c,null));for(c in i){var l=i[c];if(o=r!=null?r[c]:void 0,i.hasOwnProperty(c)&&l!==o&&(l!=null||o!=null))if(c==="style")if(o){for(a in o)!o.hasOwnProperty(a)||l&&l.hasOwnProperty(a)||(n||(n={}),n[a]="");for(a in l)l.hasOwnProperty(a)&&o[a]!==l[a]&&(n||(n={}),n[a]=l[a])}else n||(s||(s=[]),s.push(c,n)),n=l;else c==="dangerouslySetInnerHTML"?(l=l?l.__html:void 0,o=o?o.__html:void 0,l!=null&&o!==l&&(s=s||[]).push(c,l)):c==="children"?typeof l!="string"&&typeof l!="number"||(s=s||[]).push(c,""+l):c!=="suppressContentEditableWarning"&&c!=="suppressHydrationWarning"&&(Ia.hasOwnProperty(c)?(l!=null&&c==="onScroll"&&_t("scroll",t),s||o===l||(s=[])):(s=s||[]).push(c,l))}n&&(s=s||[]).push("style",n);var c=s;(e.updateQueue=c)&&(e.flags|=4)}};sx=function(t,e,n,i){n!==i&&(e.flags|=4)};function aa(t,e){if(!St)switch(t.tailMode){case"hidden":e=t.tail;for(var n=null;e!==null;)e.alternate!==null&&(n=e),e=e.sibling;n===null?t.tail=null:n.sibling=null;break;case"collapsed":n=t.tail;for(var i=null;n!==null;)n.alternate!==null&&(i=n),n=n.sibling;i===null?e||t.tail===null?t.tail=null:t.tail.sibling=null:i.sibling=null}}function Yt(t){var e=t.alternate!==null&&t.alternate.child===t.child,n=0,i=0;if(e)for(var r=t.child;r!==null;)n|=r.lanes|r.childLanes,i|=r.subtreeFlags&14680064,i|=r.flags&14680064,r.return=t,r=r.sibling;else for(r=t.child;r!==null;)n|=r.lanes|r.childLanes,i|=r.subtreeFlags,i|=r.flags,r.return=t,r=r.sibling;return t.subtreeFlags|=i,t.childLanes=n,e}function Ny(t,e,n){var i=e.pendingProps;switch(kf(e),e.tag){case 2:case 16:case 15:case 0:case 11:case 7:case 8:case 12:case 9:case 14:return Yt(e),null;case 1:return pn(e.type)&&Nl(),Yt(e),null;case 3:return i=e.stateNode,zs(),yt(hn),yt(tn),jf(),i.pendingContext&&(i.context=i.pendingContext,i.pendingContext=null),(t===null||t.child===null)&&(Eo(e)?e.flags|=4:t===null||t.memoizedState.isDehydrated&&!(e.flags&256)||(e.flags|=1024,Yn!==null&&(_d(Yn),Yn=null))),dd(t,e),Yt(e),null;case 5:Wf(e);var r=Dr(Xa.current);if(n=e.type,t!==null&&e.stateNode!=null)rx(t,e,n,i,r),t.ref!==e.ref&&(e.flags|=512,e.flags|=2097152);else{if(!i){if(e.stateNode===null)throw Error(de(166));return Yt(e),null}if(t=Dr(mi.current),Eo(e)){i=e.stateNode,n=e.type;var s=e.memoizedProps;switch(i[ui]=e,i[Wa]=s,t=(e.mode&1)!==0,n){case"dialog":_t("cancel",i),_t("close",i);break;case"iframe":case"object":case"embed":_t("load",i);break;case"video":case"audio":for(r=0;r<_a.length;r++)_t(_a[r],i);break;case"source":_t("error",i);break;case"img":case"image":case"link":_t("error",i),_t("load",i);break;case"details":_t("toggle",i);break;case"input":Yh(i,s),_t("invalid",i);break;case"select":i._wrapperState={wasMultiple:!!s.multiple},_t("invalid",i);break;case"textarea":Zh(i,s),_t("invalid",i)}Ou(n,s),r=null;for(var a in s)if(s.hasOwnProperty(a)){var o=s[a];a==="children"?typeof o=="string"?i.textContent!==o&&(s.suppressHydrationWarning!==!0&&wo(i.textContent,o,t),r=["children",o]):typeof o=="number"&&i.textContent!==""+o&&(s.suppressHydrationWarning!==!0&&wo(i.textContent,o,t),r=["children",""+o]):Ia.hasOwnProperty(a)&&o!=null&&a==="onScroll"&&_t("scroll",i)}switch(n){case"input":mo(i),Kh(i,s,!0);break;case"textarea":mo(i),Qh(i);break;case"select":case"option":break;default:typeof s.onClick=="function"&&(i.onclick=Rl)}i=r,e.updateQueue=i,i!==null&&(e.flags|=4)}else{a=r.nodeType===9?r:r.ownerDocument,t==="http://www.w3.org/1999/xhtml"&&(t=D0(n)),t==="http://www.w3.org/1999/xhtml"?n==="script"?(t=a.createElement("div"),t.innerHTML="<script><\/script>",t=t.removeChild(t.firstChild)):typeof i.is=="string"?t=a.createElement(n,{is:i.is}):(t=a.createElement(n),n==="select"&&(a=t,i.multiple?a.multiple=!0:i.size&&(a.size=i.size))):t=a.createElementNS(t,n),t[ui]=e,t[Wa]=i,ix(t,e,!1,!1),e.stateNode=t;e:{switch(a=Bu(n,i),n){case"dialog":_t("cancel",t),_t("close",t),r=i;break;case"iframe":case"object":case"embed":_t("load",t),r=i;break;case"video":case"audio":for(r=0;r<_a.length;r++)_t(_a[r],t);r=i;break;case"source":_t("error",t),r=i;break;case"img":case"image":case"link":_t("error",t),_t("load",t),r=i;break;case"details":_t("toggle",t),r=i;break;case"input":Yh(t,i),r=Du(t,i),_t("invalid",t);break;case"option":r=i;break;case"select":t._wrapperState={wasMultiple:!!i.multiple},r=Et({},i,{value:void 0}),_t("invalid",t);break;case"textarea":Zh(t,i),r=ku(t,i),_t("invalid",t);break;default:r=i}Ou(n,r),o=r;for(s in o)if(o.hasOwnProperty(s)){var l=o[s];s==="style"?k0(t,l):s==="dangerouslySetInnerHTML"?(l=l?l.__html:void 0,l!=null&&I0(t,l)):s==="children"?typeof l=="string"?(n!=="textarea"||l!=="")&&Ua(t,l):typeof l=="number"&&Ua(t,""+l):s!=="suppressContentEditableWarning"&&s!=="suppressHydrationWarning"&&s!=="autoFocus"&&(Ia.hasOwnProperty(s)?l!=null&&s==="onScroll"&&_t("scroll",t):l!=null&&Sf(t,s,l,a))}switch(n){case"input":mo(t),Kh(t,i,!1);break;case"textarea":mo(t),Qh(t);break;case"option":i.value!=null&&t.setAttribute("value",""+pr(i.value));break;case"select":t.multiple=!!i.multiple,s=i.value,s!=null?As(t,!!i.multiple,s,!1):i.defaultValue!=null&&As(t,!!i.multiple,i.defaultValue,!0);break;default:typeof r.onClick=="function"&&(t.onclick=Rl)}switch(n){case"button":case"input":case"select":case"textarea":i=!!i.autoFocus;break e;case"img":i=!0;break e;default:i=!1}}i&&(e.flags|=4)}e.ref!==null&&(e.flags|=512,e.flags|=2097152)}return Yt(e),null;case 6:if(t&&e.stateNode!=null)sx(t,e,t.memoizedProps,i);else{if(typeof i!="string"&&e.stateNode===null)throw Error(de(166));if(n=Dr(Xa.current),Dr(mi.current),Eo(e)){if(i=e.stateNode,n=e.memoizedProps,i[ui]=e,(s=i.nodeValue!==n)&&(t=En,t!==null))switch(t.tag){case 3:wo(i.nodeValue,n,(t.mode&1)!==0);break;case 5:t.memoizedProps.suppressHydrationWarning!==!0&&wo(i.nodeValue,n,(t.mode&1)!==0)}s&&(e.flags|=4)}else i=(n.nodeType===9?n:n.ownerDocument).createTextNode(i),i[ui]=e,e.stateNode=i}return Yt(e),null;case 13:if(yt(Mt),i=e.memoizedState,t===null||t.memoizedState!==null&&t.memoizedState.dehydrated!==null){if(St&&wn!==null&&e.mode&1&&!(e.flags&128))wg(),Os(),e.flags|=98560,s=!1;else if(s=Eo(e),i!==null&&i.dehydrated!==null){if(t===null){if(!s)throw Error(de(318));if(s=e.memoizedState,s=s!==null?s.dehydrated:null,!s)throw Error(de(317));s[ui]=e}else Os(),!(e.flags&128)&&(e.memoizedState=null),e.flags|=4;Yt(e),s=!1}else Yn!==null&&(_d(Yn),Yn=null),s=!0;if(!s)return e.flags&65536?e:null}return e.flags&128?(e.lanes=n,e):(i=i!==null,i!==(t!==null&&t.memoizedState!==null)&&i&&(e.child.flags|=8192,e.mode&1&&(t===null||Mt.current&1?kt===0&&(kt=3):ih())),e.updateQueue!==null&&(e.flags|=4),Yt(e),null);case 4:return zs(),dd(t,e),t===null&&Ha(e.stateNode.containerInfo),Yt(e),null;case 10:return zf(e.type._context),Yt(e),null;case 17:return pn(e.type)&&Nl(),Yt(e),null;case 19:if(yt(Mt),s=e.memoizedState,s===null)return Yt(e),null;if(i=(e.flags&128)!==0,a=s.rendering,a===null)if(i)aa(s,!1);else{if(kt!==0||t!==null&&t.flags&128)for(t=e.child;t!==null;){if(a=Fl(t),a!==null){for(e.flags|=128,aa(s,!1),i=a.updateQueue,i!==null&&(e.updateQueue=i,e.flags|=4),e.subtreeFlags=0,i=n,n=e.child;n!==null;)s=n,t=i,s.flags&=14680066,a=s.alternate,a===null?(s.childLanes=0,s.lanes=t,s.child=null,s.subtreeFlags=0,s.memoizedProps=null,s.memoizedState=null,s.updateQueue=null,s.dependencies=null,s.stateNode=null):(s.childLanes=a.childLanes,s.lanes=a.lanes,s.child=a.child,s.subtreeFlags=0,s.deletions=null,s.memoizedProps=a.memoizedProps,s.memoizedState=a.memoizedState,s.updateQueue=a.updateQueue,s.type=a.type,t=a.dependencies,s.dependencies=t===null?null:{lanes:t.lanes,firstContext:t.firstContext}),n=n.sibling;return xt(Mt,Mt.current&1|2),e.child}t=t.sibling}s.tail!==null&&Nt()>Hs&&(e.flags|=128,i=!0,aa(s,!1),e.lanes=4194304)}else{if(!i)if(t=Fl(a),t!==null){if(e.flags|=128,i=!0,n=t.updateQueue,n!==null&&(e.updateQueue=n,e.flags|=4),aa(s,!0),s.tail===null&&s.tailMode==="hidden"&&!a.alternate&&!St)return Yt(e),null}else 2*Nt()-s.renderingStartTime>Hs&&n!==1073741824&&(e.flags|=128,i=!0,aa(s,!1),e.lanes=4194304);s.isBackwards?(a.sibling=e.child,e.child=a):(n=s.last,n!==null?n.sibling=a:e.child=a,s.last=a)}return s.tail!==null?(e=s.tail,s.rendering=e,s.tail=e.sibling,s.renderingStartTime=Nt(),e.sibling=null,n=Mt.current,xt(Mt,i?n&1|2:n&1),e):(Yt(e),null);case 22:case 23:return nh(),i=e.memoizedState!==null,t!==null&&t.memoizedState!==null!==i&&(e.flags|=8192),i&&e.mode&1?Mn&1073741824&&(Yt(e),e.subtreeFlags&6&&(e.flags|=8192)):Yt(e),null;case 24:return null;case 25:return null}throw Error(de(156,e.tag))}function Py(t,e){switch(kf(e),e.tag){case 1:return pn(e.type)&&Nl(),t=e.flags,t&65536?(e.flags=t&-65537|128,e):null;case 3:return zs(),yt(hn),yt(tn),jf(),t=e.flags,t&65536&&!(t&128)?(e.flags=t&-65537|128,e):null;case 5:return Wf(e),null;case 13:if(yt(Mt),t=e.memoizedState,t!==null&&t.dehydrated!==null){if(e.alternate===null)throw Error(de(340));Os()}return t=e.flags,t&65536?(e.flags=t&-65537|128,e):null;case 19:return yt(Mt),null;case 4:return zs(),null;case 10:return zf(e.type._context),null;case 22:case 23:return nh(),null;case 24:return null;default:return null}}var Ao=!1,Qt=!1,Ly=typeof WeakSet=="function"?WeakSet:Set,Pe=null;function Es(t,e){var n=t.ref;if(n!==null)if(typeof n=="function")try{n(null)}catch(i){Tt(t,e,i)}else n.current=null}function fd(t,e,n){try{n()}catch(i){Tt(t,e,i)}}var Vp=!1;function Dy(t,e){if(Yu=Tl,t=ug(),If(t)){if("selectionStart"in t)var n={start:t.selectionStart,end:t.selectionEnd};else e:{n=(n=t.ownerDocument)&&n.defaultView||window;var i=n.getSelection&&n.getSelection();if(i&&i.rangeCount!==0){n=i.anchorNode;var r=i.anchorOffset,s=i.focusNode;i=i.focusOffset;try{n.nodeType,s.nodeType}catch{n=null;break e}var a=0,o=-1,l=-1,c=0,h=0,f=t,u=null;t:for(;;){for(var p;f!==n||r!==0&&f.nodeType!==3||(o=a+r),f!==s||i!==0&&f.nodeType!==3||(l=a+i),f.nodeType===3&&(a+=f.nodeValue.length),(p=f.firstChild)!==null;)u=f,f=p;for(;;){if(f===t)break t;if(u===n&&++c===r&&(o=a),u===s&&++h===i&&(l=a),(p=f.nextSibling)!==null)break;f=u,u=f.parentNode}f=p}n=o===-1||l===-1?null:{start:o,end:l}}else n=null}n=n||{start:0,end:0}}else n=null;for(Ku={focusedElem:t,selectionRange:n},Tl=!1,Pe=e;Pe!==null;)if(e=Pe,t=e.child,(e.subtreeFlags&1028)!==0&&t!==null)t.return=e,Pe=t;else for(;Pe!==null;){e=Pe;try{var g=e.alternate;if(e.flags&1024)switch(e.tag){case 0:case 11:case 15:break;case 1:if(g!==null){var S=g.memoizedProps,v=g.memoizedState,d=e.stateNode,x=d.getSnapshotBeforeUpdate(e.elementType===e.type?S:$n(e.type,S),v);d.__reactInternalSnapshotBeforeUpdate=x}break;case 3:var y=e.stateNode.containerInfo;y.nodeType===1?y.textContent="":y.nodeType===9&&y.documentElement&&y.removeChild(y.documentElement);break;case 5:case 6:case 4:case 17:break;default:throw Error(de(163))}}catch(M){Tt(e,e.return,M)}if(t=e.sibling,t!==null){t.return=e.return,Pe=t;break}Pe=e.return}return g=Vp,Vp=!1,g}function Ca(t,e,n){var i=e.updateQueue;if(i=i!==null?i.lastEffect:null,i!==null){var r=i=i.next;do{if((r.tag&t)===t){var s=r.destroy;r.destroy=void 0,s!==void 0&&fd(e,n,s)}r=r.next}while(r!==i)}}function lc(t,e){if(e=e.updateQueue,e=e!==null?e.lastEffect:null,e!==null){var n=e=e.next;do{if((n.tag&t)===t){var i=n.create;n.destroy=i()}n=n.next}while(n!==e)}}function hd(t){var e=t.ref;if(e!==null){var n=t.stateNode;switch(t.tag){case 5:t=n;break;default:t=n}typeof e=="function"?e(t):e.current=t}}function ax(t){var e=t.alternate;e!==null&&(t.alternate=null,ax(e)),t.child=null,t.deletions=null,t.sibling=null,t.tag===5&&(e=t.stateNode,e!==null&&(delete e[ui],delete e[Wa],delete e[Ju],delete e[my],delete e[gy])),t.stateNode=null,t.return=null,t.dependencies=null,t.memoizedProps=null,t.memoizedState=null,t.pendingProps=null,t.stateNode=null,t.updateQueue=null}function ox(t){return t.tag===5||t.tag===3||t.tag===4}function Hp(t){e:for(;;){for(;t.sibling===null;){if(t.return===null||ox(t.return))return null;t=t.return}for(t.sibling.return=t.return,t=t.sibling;t.tag!==5&&t.tag!==6&&t.tag!==18;){if(t.flags&2||t.child===null||t.tag===4)continue e;t.child.return=t,t=t.child}if(!(t.flags&2))return t.stateNode}}function pd(t,e,n){var i=t.tag;if(i===5||i===6)t=t.stateNode,e?n.nodeType===8?n.parentNode.insertBefore(t,e):n.insertBefore(t,e):(n.nodeType===8?(e=n.parentNode,e.insertBefore(t,n)):(e=n,e.appendChild(t)),n=n._reactRootContainer,n!=null||e.onclick!==null||(e.onclick=Rl));else if(i!==4&&(t=t.child,t!==null))for(pd(t,e,n),t=t.sibling;t!==null;)pd(t,e,n),t=t.sibling}function md(t,e,n){var i=t.tag;if(i===5||i===6)t=t.stateNode,e?n.insertBefore(t,e):n.appendChild(t);else if(i!==4&&(t=t.child,t!==null))for(md(t,e,n),t=t.sibling;t!==null;)md(t,e,n),t=t.sibling}var Gt=null,qn=!1;function Wi(t,e,n){for(n=n.child;n!==null;)lx(t,e,n),n=n.sibling}function lx(t,e,n){if(pi&&typeof pi.onCommitFiberUnmount=="function")try{pi.onCommitFiberUnmount(ec,n)}catch{}switch(n.tag){case 5:Qt||Es(n,e);case 6:var i=Gt,r=qn;Gt=null,Wi(t,e,n),Gt=i,qn=r,Gt!==null&&(qn?(t=Gt,n=n.stateNode,t.nodeType===8?t.parentNode.removeChild(n):t.removeChild(n)):Gt.removeChild(n.stateNode));break;case 18:Gt!==null&&(qn?(t=Gt,n=n.stateNode,t.nodeType===8?Oc(t.parentNode,n):t.nodeType===1&&Oc(t,n),Ba(t)):Oc(Gt,n.stateNode));break;case 4:i=Gt,r=qn,Gt=n.stateNode.containerInfo,qn=!0,Wi(t,e,n),Gt=i,qn=r;break;case 0:case 11:case 14:case 15:if(!Qt&&(i=n.updateQueue,i!==null&&(i=i.lastEffect,i!==null))){r=i=i.next;do{var s=r,a=s.destroy;s=s.tag,a!==void 0&&(s&2||s&4)&&fd(n,e,a),r=r.next}while(r!==i)}Wi(t,e,n);break;case 1:if(!Qt&&(Es(n,e),i=n.stateNode,typeof i.componentWillUnmount=="function"))try{i.props=n.memoizedProps,i.state=n.memoizedState,i.componentWillUnmount()}catch(o){Tt(n,e,o)}Wi(t,e,n);break;case 21:Wi(t,e,n);break;case 22:n.mode&1?(Qt=(i=Qt)||n.memoizedState!==null,Wi(t,e,n),Qt=i):Wi(t,e,n);break;default:Wi(t,e,n)}}function Gp(t){var e=t.updateQueue;if(e!==null){t.updateQueue=null;var n=t.stateNode;n===null&&(n=t.stateNode=new Ly),e.forEach(function(i){var r=Hy.bind(null,t,i);n.has(i)||(n.add(i),i.then(r,r))})}}function Gn(t,e){var n=e.deletions;if(n!==null)for(var i=0;i<n.length;i++){var r=n[i];try{var s=t,a=e,o=a;e:for(;o!==null;){switch(o.tag){case 5:Gt=o.stateNode,qn=!1;break e;case 3:Gt=o.stateNode.containerInfo,qn=!0;break e;case 4:Gt=o.stateNode.containerInfo,qn=!0;break e}o=o.return}if(Gt===null)throw Error(de(160));lx(s,a,r),Gt=null,qn=!1;var l=r.alternate;l!==null&&(l.return=null),r.return=null}catch(c){Tt(r,e,c)}}if(e.subtreeFlags&12854)for(e=e.child;e!==null;)cx(e,t),e=e.sibling}function cx(t,e){var n=t.alternate,i=t.flags;switch(t.tag){case 0:case 11:case 14:case 15:if(Gn(e,t),si(t),i&4){try{Ca(3,t,t.return),lc(3,t)}catch(S){Tt(t,t.return,S)}try{Ca(5,t,t.return)}catch(S){Tt(t,t.return,S)}}break;case 1:Gn(e,t),si(t),i&512&&n!==null&&Es(n,n.return);break;case 5:if(Gn(e,t),si(t),i&512&&n!==null&&Es(n,n.return),t.flags&32){var r=t.stateNode;try{Ua(r,"")}catch(S){Tt(t,t.return,S)}}if(i&4&&(r=t.stateNode,r!=null)){var s=t.memoizedProps,a=n!==null?n.memoizedProps:s,o=t.type,l=t.updateQueue;if(t.updateQueue=null,l!==null)try{o==="input"&&s.type==="radio"&&s.name!=null&&P0(r,s),Bu(o,a);var c=Bu(o,s);for(a=0;a<l.length;a+=2){var h=l[a],f=l[a+1];h==="style"?k0(r,f):h==="dangerouslySetInnerHTML"?I0(r,f):h==="children"?Ua(r,f):Sf(r,h,f,c)}switch(o){case"input":Iu(r,s);break;case"textarea":L0(r,s);break;case"select":var u=r._wrapperState.wasMultiple;r._wrapperState.wasMultiple=!!s.multiple;var p=s.value;p!=null?As(r,!!s.multiple,p,!1):u!==!!s.multiple&&(s.defaultValue!=null?As(r,!!s.multiple,s.defaultValue,!0):As(r,!!s.multiple,s.multiple?[]:"",!1))}r[Wa]=s}catch(S){Tt(t,t.return,S)}}break;case 6:if(Gn(e,t),si(t),i&4){if(t.stateNode===null)throw Error(de(162));r=t.stateNode,s=t.memoizedProps;try{r.nodeValue=s}catch(S){Tt(t,t.return,S)}}break;case 3:if(Gn(e,t),si(t),i&4&&n!==null&&n.memoizedState.isDehydrated)try{Ba(e.containerInfo)}catch(S){Tt(t,t.return,S)}break;case 4:Gn(e,t),si(t);break;case 13:Gn(e,t),si(t),r=t.child,r.flags&8192&&(s=r.memoizedState!==null,r.stateNode.isHidden=s,!s||r.alternate!==null&&r.alternate.memoizedState!==null||(eh=Nt())),i&4&&Gp(t);break;case 22:if(h=n!==null&&n.memoizedState!==null,t.mode&1?(Qt=(c=Qt)||h,Gn(e,t),Qt=c):Gn(e,t),si(t),i&8192){if(c=t.memoizedState!==null,(t.stateNode.isHidden=c)&&!h&&t.mode&1)for(Pe=t,h=t.child;h!==null;){for(f=Pe=h;Pe!==null;){switch(u=Pe,p=u.child,u.tag){case 0:case 11:case 14:case 15:Ca(4,u,u.return);break;case 1:Es(u,u.return);var g=u.stateNode;if(typeof g.componentWillUnmount=="function"){i=u,n=u.return;try{e=i,g.props=e.memoizedProps,g.state=e.memoizedState,g.componentWillUnmount()}catch(S){Tt(i,n,S)}}break;case 5:Es(u,u.return);break;case 22:if(u.memoizedState!==null){jp(f);continue}}p!==null?(p.return=u,Pe=p):jp(f)}h=h.sibling}e:for(h=null,f=t;;){if(f.tag===5){if(h===null){h=f;try{r=f.stateNode,c?(s=r.style,typeof s.setProperty=="function"?s.setProperty("display","none","important"):s.display="none"):(o=f.stateNode,l=f.memoizedProps.style,a=l!=null&&l.hasOwnProperty("display")?l.display:null,o.style.display=U0("display",a))}catch(S){Tt(t,t.return,S)}}}else if(f.tag===6){if(h===null)try{f.stateNode.nodeValue=c?"":f.memoizedProps}catch(S){Tt(t,t.return,S)}}else if((f.tag!==22&&f.tag!==23||f.memoizedState===null||f===t)&&f.child!==null){f.child.return=f,f=f.child;continue}if(f===t)break e;for(;f.sibling===null;){if(f.return===null||f.return===t)break e;h===f&&(h=null),f=f.return}h===f&&(h=null),f.sibling.return=f.return,f=f.sibling}}break;case 19:Gn(e,t),si(t),i&4&&Gp(t);break;case 21:break;default:Gn(e,t),si(t)}}function si(t){var e=t.flags;if(e&2){try{e:{for(var n=t.return;n!==null;){if(ox(n)){var i=n;break e}n=n.return}throw Error(de(160))}switch(i.tag){case 5:var r=i.stateNode;i.flags&32&&(Ua(r,""),i.flags&=-33);var s=Hp(t);md(t,s,r);break;case 3:case 4:var a=i.stateNode.containerInfo,o=Hp(t);pd(t,o,a);break;default:throw Error(de(161))}}catch(l){Tt(t,t.return,l)}t.flags&=-3}e&4096&&(t.flags&=-4097)}function Iy(t,e,n){Pe=t,ux(t)}function ux(t,e,n){for(var i=(t.mode&1)!==0;Pe!==null;){var r=Pe,s=r.child;if(r.tag===22&&i){var a=r.memoizedState!==null||Ao;if(!a){var o=r.alternate,l=o!==null&&o.memoizedState!==null||Qt;o=Ao;var c=Qt;if(Ao=a,(Qt=l)&&!c)for(Pe=r;Pe!==null;)a=Pe,l=a.child,a.tag===22&&a.memoizedState!==null?Xp(r):l!==null?(l.return=a,Pe=l):Xp(r);for(;s!==null;)Pe=s,ux(s),s=s.sibling;Pe=r,Ao=o,Qt=c}Wp(t)}else r.subtreeFlags&8772&&s!==null?(s.return=r,Pe=s):Wp(t)}}function Wp(t){for(;Pe!==null;){var e=Pe;if(e.flags&8772){var n=e.alternate;try{if(e.flags&8772)switch(e.tag){case 0:case 11:case 15:Qt||lc(5,e);break;case 1:var i=e.stateNode;if(e.flags&4&&!Qt)if(n===null)i.componentDidMount();else{var r=e.elementType===e.type?n.memoizedProps:$n(e.type,n.memoizedProps);i.componentDidUpdate(r,n.memoizedState,i.__reactInternalSnapshotBeforeUpdate)}var s=e.updateQueue;s!==null&&Cp(e,s,i);break;case 3:var a=e.updateQueue;if(a!==null){if(n=null,e.child!==null)switch(e.child.tag){case 5:n=e.child.stateNode;break;case 1:n=e.child.stateNode}Cp(e,a,n)}break;case 5:var o=e.stateNode;if(n===null&&e.flags&4){n=o;var l=e.memoizedProps;switch(e.type){case"button":case"input":case"select":case"textarea":l.autoFocus&&n.focus();break;case"img":l.src&&(n.src=l.src)}}break;case 6:break;case 4:break;case 12:break;case 13:if(e.memoizedState===null){var c=e.alternate;if(c!==null){var h=c.memoizedState;if(h!==null){var f=h.dehydrated;f!==null&&Ba(f)}}}break;case 19:case 17:case 21:case 22:case 23:case 25:break;default:throw Error(de(163))}Qt||e.flags&512&&hd(e)}catch(u){Tt(e,e.return,u)}}if(e===t){Pe=null;break}if(n=e.sibling,n!==null){n.return=e.return,Pe=n;break}Pe=e.return}}function jp(t){for(;Pe!==null;){var e=Pe;if(e===t){Pe=null;break}var n=e.sibling;if(n!==null){n.return=e.return,Pe=n;break}Pe=e.return}}function Xp(t){for(;Pe!==null;){var e=Pe;try{switch(e.tag){case 0:case 11:case 15:var n=e.return;try{lc(4,e)}catch(l){Tt(e,n,l)}break;case 1:var i=e.stateNode;if(typeof i.componentDidMount=="function"){var r=e.return;try{i.componentDidMount()}catch(l){Tt(e,r,l)}}var s=e.return;try{hd(e)}catch(l){Tt(e,s,l)}break;case 5:var a=e.return;try{hd(e)}catch(l){Tt(e,a,l)}}}catch(l){Tt(e,e.return,l)}if(e===t){Pe=null;break}var o=e.sibling;if(o!==null){o.return=e.return,Pe=o;break}Pe=e.return}}var Uy=Math.ceil,zl=zi.ReactCurrentDispatcher,Qf=zi.ReactCurrentOwner,Bn=zi.ReactCurrentBatchConfig,ct=0,Vt=null,Dt=null,jt=0,Mn=0,bs=vr(0),kt=0,Ka=null,Vr=0,cc=0,Jf=0,Ra=null,dn=null,eh=0,Hs=1/0,Ti=null,Vl=!1,gd=null,dr=null,Co=!1,rr=null,Hl=0,Na=0,xd=null,dl=-1,fl=0;function an(){return ct&6?Nt():dl!==-1?dl:dl=Nt()}function fr(t){return t.mode&1?ct&2&&jt!==0?jt&-jt:vy.transition!==null?(fl===0&&(fl=q0()),fl):(t=ft,t!==0||(t=window.event,t=t===void 0?16:tg(t.type)),t):1}function ei(t,e,n,i){if(50<Na)throw Na=0,xd=null,Error(de(185));io(t,n,i),(!(ct&2)||t!==Vt)&&(t===Vt&&(!(ct&2)&&(cc|=n),kt===4&&tr(t,jt)),mn(t,i),n===1&&ct===0&&!(e.mode&1)&&(Hs=Nt()+500,sc&&_r()))}function mn(t,e){var n=t.callbackNode;v_(t,e);var i=bl(t,t===Vt?jt:0);if(i===0)n!==null&&tp(n),t.callbackNode=null,t.callbackPriority=0;else if(e=i&-i,t.callbackPriority!==e){if(n!=null&&tp(n),e===1)t.tag===0?xy($p.bind(null,t)):yg($p.bind(null,t)),hy(function(){!(ct&6)&&_r()}),n=null;else{switch(Y0(i)){case 1:n=Tf;break;case 4:n=X0;break;case 16:n=El;break;case 536870912:n=$0;break;default:n=El}n=vx(n,dx.bind(null,t))}t.callbackPriority=e,t.callbackNode=n}}function dx(t,e){if(dl=-1,fl=0,ct&6)throw Error(de(327));var n=t.callbackNode;if(Ls()&&t.callbackNode!==n)return null;var i=bl(t,t===Vt?jt:0);if(i===0)return null;if(i&30||i&t.expiredLanes||e)e=Gl(t,i);else{e=i;var r=ct;ct|=2;var s=hx();(Vt!==t||jt!==e)&&(Ti=null,Hs=Nt()+500,kr(t,e));do try{Oy();break}catch(o){fx(t,o)}while(!0);Bf(),zl.current=s,ct=r,Dt!==null?e=0:(Vt=null,jt=0,e=kt)}if(e!==0){if(e===2&&(r=Wu(t),r!==0&&(i=r,e=vd(t,r))),e===1)throw n=Ka,kr(t,0),tr(t,i),mn(t,Nt()),n;if(e===6)tr(t,i);else{if(r=t.current.alternate,!(i&30)&&!ky(r)&&(e=Gl(t,i),e===2&&(s=Wu(t),s!==0&&(i=s,e=vd(t,s))),e===1))throw n=Ka,kr(t,0),tr(t,i),mn(t,Nt()),n;switch(t.finishedWork=r,t.finishedLanes=i,e){case 0:case 1:throw Error(de(345));case 2:Tr(t,dn,Ti);break;case 3:if(tr(t,i),(i&130023424)===i&&(e=eh+500-Nt(),10<e)){if(bl(t,0)!==0)break;if(r=t.suspendedLanes,(r&i)!==i){an(),t.pingedLanes|=t.suspendedLanes&r;break}t.timeoutHandle=Qu(Tr.bind(null,t,dn,Ti),e);break}Tr(t,dn,Ti);break;case 4:if(tr(t,i),(i&4194240)===i)break;for(e=t.eventTimes,r=-1;0<i;){var a=31-Jn(i);s=1<<a,a=e[a],a>r&&(r=a),i&=~s}if(i=r,i=Nt()-i,i=(120>i?120:480>i?480:1080>i?1080:1920>i?1920:3e3>i?3e3:4320>i?4320:1960*Uy(i/1960))-i,10<i){t.timeoutHandle=Qu(Tr.bind(null,t,dn,Ti),i);break}Tr(t,dn,Ti);break;case 5:Tr(t,dn,Ti);break;default:throw Error(de(329))}}}return mn(t,Nt()),t.callbackNode===n?dx.bind(null,t):null}function vd(t,e){var n=Ra;return t.current.memoizedState.isDehydrated&&(kr(t,e).flags|=256),t=Gl(t,e),t!==2&&(e=dn,dn=n,e!==null&&_d(e)),t}function _d(t){dn===null?dn=t:dn.push.apply(dn,t)}function ky(t){for(var e=t;;){if(e.flags&16384){var n=e.updateQueue;if(n!==null&&(n=n.stores,n!==null))for(var i=0;i<n.length;i++){var r=n[i],s=r.getSnapshot;r=r.value;try{if(!ti(s(),r))return!1}catch{return!1}}}if(n=e.child,e.subtreeFlags&16384&&n!==null)n.return=e,e=n;else{if(e===t)break;for(;e.sibling===null;){if(e.return===null||e.return===t)return!0;e=e.return}e.sibling.return=e.return,e=e.sibling}}return!0}function tr(t,e){for(e&=~Jf,e&=~cc,t.suspendedLanes|=e,t.pingedLanes&=~e,t=t.expirationTimes;0<e;){var n=31-Jn(e),i=1<<n;t[n]=-1,e&=~i}}function $p(t){if(ct&6)throw Error(de(327));Ls();var e=bl(t,0);if(!(e&1))return mn(t,Nt()),null;var n=Gl(t,e);if(t.tag!==0&&n===2){var i=Wu(t);i!==0&&(e=i,n=vd(t,i))}if(n===1)throw n=Ka,kr(t,0),tr(t,e),mn(t,Nt()),n;if(n===6)throw Error(de(345));return t.finishedWork=t.current.alternate,t.finishedLanes=e,Tr(t,dn,Ti),mn(t,Nt()),null}function th(t,e){var n=ct;ct|=1;try{return t(e)}finally{ct=n,ct===0&&(Hs=Nt()+500,sc&&_r())}}function Hr(t){rr!==null&&rr.tag===0&&!(ct&6)&&Ls();var e=ct;ct|=1;var n=Bn.transition,i=ft;try{if(Bn.transition=null,ft=1,t)return t()}finally{ft=i,Bn.transition=n,ct=e,!(ct&6)&&_r()}}function nh(){Mn=bs.current,yt(bs)}function kr(t,e){t.finishedWork=null,t.finishedLanes=0;var n=t.timeoutHandle;if(n!==-1&&(t.timeoutHandle=-1,fy(n)),Dt!==null)for(n=Dt.return;n!==null;){var i=n;switch(kf(i),i.tag){case 1:i=i.type.childContextTypes,i!=null&&Nl();break;case 3:zs(),yt(hn),yt(tn),jf();break;case 5:Wf(i);break;case 4:zs();break;case 13:yt(Mt);break;case 19:yt(Mt);break;case 10:zf(i.type._context);break;case 22:case 23:nh()}n=n.return}if(Vt=t,Dt=t=hr(t.current,null),jt=Mn=e,kt=0,Ka=null,Jf=cc=Vr=0,dn=Ra=null,Lr!==null){for(e=0;e<Lr.length;e++)if(n=Lr[e],i=n.interleaved,i!==null){n.interleaved=null;var r=i.next,s=n.pending;if(s!==null){var a=s.next;s.next=r,i.next=a}n.pending=i}Lr=null}return t}function fx(t,e){do{var n=Dt;try{if(Bf(),ll.current=Bl,Ol){for(var i=wt.memoizedState;i!==null;){var r=i.queue;r!==null&&(r.pending=null),i=i.next}Ol=!1}if(zr=0,zt=Ut=wt=null,Aa=!1,$a=0,Qf.current=null,n===null||n.return===null){kt=1,Ka=e,Dt=null;break}e:{var s=t,a=n.return,o=n,l=e;if(e=jt,o.flags|=32768,l!==null&&typeof l=="object"&&typeof l.then=="function"){var c=l,h=o,f=h.tag;if(!(h.mode&1)&&(f===0||f===11||f===15)){var u=h.alternate;u?(h.updateQueue=u.updateQueue,h.memoizedState=u.memoizedState,h.lanes=u.lanes):(h.updateQueue=null,h.memoizedState=null)}var p=Ip(a);if(p!==null){p.flags&=-257,Up(p,a,o,s,e),p.mode&1&&Dp(s,c,e),e=p,l=c;var g=e.updateQueue;if(g===null){var S=new Set;S.add(l),e.updateQueue=S}else g.add(l);break e}else{if(!(e&1)){Dp(s,c,e),ih();break e}l=Error(de(426))}}else if(St&&o.mode&1){var v=Ip(a);if(v!==null){!(v.flags&65536)&&(v.flags|=256),Up(v,a,o,s,e),Ff(Vs(l,o));break e}}s=l=Vs(l,o),kt!==4&&(kt=2),Ra===null?Ra=[s]:Ra.push(s),s=a;do{switch(s.tag){case 3:s.flags|=65536,e&=-e,s.lanes|=e;var d=Yg(s,l,e);Ap(s,d);break e;case 1:o=l;var x=s.type,y=s.stateNode;if(!(s.flags&128)&&(typeof x.getDerivedStateFromError=="function"||y!==null&&typeof y.componentDidCatch=="function"&&(dr===null||!dr.has(y)))){s.flags|=65536,e&=-e,s.lanes|=e;var M=Kg(s,o,e);Ap(s,M);break e}}s=s.return}while(s!==null)}mx(n)}catch(E){e=E,Dt===n&&n!==null&&(Dt=n=n.return);continue}break}while(!0)}function hx(){var t=zl.current;return zl.current=Bl,t===null?Bl:t}function ih(){(kt===0||kt===3||kt===2)&&(kt=4),Vt===null||!(Vr&268435455)&&!(cc&268435455)||tr(Vt,jt)}function Gl(t,e){var n=ct;ct|=2;var i=hx();(Vt!==t||jt!==e)&&(Ti=null,kr(t,e));do try{Fy();break}catch(r){fx(t,r)}while(!0);if(Bf(),ct=n,zl.current=i,Dt!==null)throw Error(de(261));return Vt=null,jt=0,kt}function Fy(){for(;Dt!==null;)px(Dt)}function Oy(){for(;Dt!==null&&!c_();)px(Dt)}function px(t){var e=xx(t.alternate,t,Mn);t.memoizedProps=t.pendingProps,e===null?mx(t):Dt=e,Qf.current=null}function mx(t){var e=t;do{var n=e.alternate;if(t=e.return,e.flags&32768){if(n=Py(n,e),n!==null){n.flags&=32767,Dt=n;return}if(t!==null)t.flags|=32768,t.subtreeFlags=0,t.deletions=null;else{kt=6,Dt=null;return}}else if(n=Ny(n,e,Mn),n!==null){Dt=n;return}if(e=e.sibling,e!==null){Dt=e;return}Dt=e=t}while(e!==null);kt===0&&(kt=5)}function Tr(t,e,n){var i=ft,r=Bn.transition;try{Bn.transition=null,ft=1,By(t,e,n,i)}finally{Bn.transition=r,ft=i}return null}function By(t,e,n,i){do Ls();while(rr!==null);if(ct&6)throw Error(de(327));n=t.finishedWork;var r=t.finishedLanes;if(n===null)return null;if(t.finishedWork=null,t.finishedLanes=0,n===t.current)throw Error(de(177));t.callbackNode=null,t.callbackPriority=0;var s=n.lanes|n.childLanes;if(__(t,s),t===Vt&&(Dt=Vt=null,jt=0),!(n.subtreeFlags&2064)&&!(n.flags&2064)||Co||(Co=!0,vx(El,function(){return Ls(),null})),s=(n.flags&15990)!==0,n.subtreeFlags&15990||s){s=Bn.transition,Bn.transition=null;var a=ft;ft=1;var o=ct;ct|=4,Qf.current=null,Dy(t,n),cx(n,t),sy(Ku),Tl=!!Yu,Ku=Yu=null,t.current=n,Iy(n),u_(),ct=o,ft=a,Bn.transition=s}else t.current=n;if(Co&&(Co=!1,rr=t,Hl=r),s=t.pendingLanes,s===0&&(dr=null),h_(n.stateNode),mn(t,Nt()),e!==null)for(i=t.onRecoverableError,n=0;n<e.length;n++)r=e[n],i(r.value,{componentStack:r.stack,digest:r.digest});if(Vl)throw Vl=!1,t=gd,gd=null,t;return Hl&1&&t.tag!==0&&Ls(),s=t.pendingLanes,s&1?t===xd?Na++:(Na=0,xd=t):Na=0,_r(),null}function Ls(){if(rr!==null){var t=Y0(Hl),e=Bn.transition,n=ft;try{if(Bn.transition=null,ft=16>t?16:t,rr===null)var i=!1;else{if(t=rr,rr=null,Hl=0,ct&6)throw Error(de(331));var r=ct;for(ct|=4,Pe=t.current;Pe!==null;){var s=Pe,a=s.child;if(Pe.flags&16){var o=s.deletions;if(o!==null){for(var l=0;l<o.length;l++){var c=o[l];for(Pe=c;Pe!==null;){var h=Pe;switch(h.tag){case 0:case 11:case 15:Ca(8,h,s)}var f=h.child;if(f!==null)f.return=h,Pe=f;else for(;Pe!==null;){h=Pe;var u=h.sibling,p=h.return;if(ax(h),h===c){Pe=null;break}if(u!==null){u.return=p,Pe=u;break}Pe=p}}}var g=s.alternate;if(g!==null){var S=g.child;if(S!==null){g.child=null;do{var v=S.sibling;S.sibling=null,S=v}while(S!==null)}}Pe=s}}if(s.subtreeFlags&2064&&a!==null)a.return=s,Pe=a;else e:for(;Pe!==null;){if(s=Pe,s.flags&2048)switch(s.tag){case 0:case 11:case 15:Ca(9,s,s.return)}var d=s.sibling;if(d!==null){d.return=s.return,Pe=d;break e}Pe=s.return}}var x=t.current;for(Pe=x;Pe!==null;){a=Pe;var y=a.child;if(a.subtreeFlags&2064&&y!==null)y.return=a,Pe=y;else e:for(a=x;Pe!==null;){if(o=Pe,o.flags&2048)try{switch(o.tag){case 0:case 11:case 15:lc(9,o)}}catch(E){Tt(o,o.return,E)}if(o===a){Pe=null;break e}var M=o.sibling;if(M!==null){M.return=o.return,Pe=M;break e}Pe=o.return}}if(ct=r,_r(),pi&&typeof pi.onPostCommitFiberRoot=="function")try{pi.onPostCommitFiberRoot(ec,t)}catch{}i=!0}return i}finally{ft=n,Bn.transition=e}}return!1}function qp(t,e,n){e=Vs(n,e),e=Yg(t,e,1),t=ur(t,e,1),e=an(),t!==null&&(io(t,1,e),mn(t,e))}function Tt(t,e,n){if(t.tag===3)qp(t,t,n);else for(;e!==null;){if(e.tag===3){qp(e,t,n);break}else if(e.tag===1){var i=e.stateNode;if(typeof e.type.getDerivedStateFromError=="function"||typeof i.componentDidCatch=="function"&&(dr===null||!dr.has(i))){t=Vs(n,t),t=Kg(e,t,1),e=ur(e,t,1),t=an(),e!==null&&(io(e,1,t),mn(e,t));break}}e=e.return}}function zy(t,e,n){var i=t.pingCache;i!==null&&i.delete(e),e=an(),t.pingedLanes|=t.suspendedLanes&n,Vt===t&&(jt&n)===n&&(kt===4||kt===3&&(jt&130023424)===jt&&500>Nt()-eh?kr(t,0):Jf|=n),mn(t,e)}function gx(t,e){e===0&&(t.mode&1?(e=vo,vo<<=1,!(vo&130023424)&&(vo=4194304)):e=1);var n=an();t=ki(t,e),t!==null&&(io(t,e,n),mn(t,n))}function Vy(t){var e=t.memoizedState,n=0;e!==null&&(n=e.retryLane),gx(t,n)}function Hy(t,e){var n=0;switch(t.tag){case 13:var i=t.stateNode,r=t.memoizedState;r!==null&&(n=r.retryLane);break;case 19:i=t.stateNode;break;default:throw Error(de(314))}i!==null&&i.delete(e),gx(t,n)}var xx;xx=function(t,e,n){if(t!==null)if(t.memoizedProps!==e.pendingProps||hn.current)fn=!0;else{if(!(t.lanes&n)&&!(e.flags&128))return fn=!1,Ry(t,e,n);fn=!!(t.flags&131072)}else fn=!1,St&&e.flags&1048576&&Sg(e,Dl,e.index);switch(e.lanes=0,e.tag){case 2:var i=e.type;ul(t,e),t=e.pendingProps;var r=Fs(e,tn.current);Ps(e,n),r=$f(null,e,i,t,r,n);var s=qf();return e.flags|=1,typeof r=="object"&&r!==null&&typeof r.render=="function"&&r.$$typeof===void 0?(e.tag=1,e.memoizedState=null,e.updateQueue=null,pn(i)?(s=!0,Pl(e)):s=!1,e.memoizedState=r.state!==null&&r.state!==void 0?r.state:null,Hf(e),r.updater=oc,e.stateNode=r,r._reactInternals=e,sd(e,i,t,n),e=ld(null,e,i,!0,s,n)):(e.tag=0,St&&s&&Uf(e),sn(null,e,r,n),e=e.child),e;case 16:i=e.elementType;e:{switch(ul(t,e),t=e.pendingProps,r=i._init,i=r(i._payload),e.type=i,r=e.tag=Wy(i),t=$n(i,t),r){case 0:e=od(null,e,i,t,n);break e;case 1:e=Op(null,e,i,t,n);break e;case 11:e=kp(null,e,i,t,n);break e;case 14:e=Fp(null,e,i,$n(i.type,t),n);break e}throw Error(de(306,i,""))}return e;case 0:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:$n(i,r),od(t,e,i,r,n);case 1:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:$n(i,r),Op(t,e,i,r,n);case 3:e:{if(ex(e),t===null)throw Error(de(387));i=e.pendingProps,s=e.memoizedState,r=s.element,Ag(t,e),kl(e,i,null,n);var a=e.memoizedState;if(i=a.element,s.isDehydrated)if(s={element:i,isDehydrated:!1,cache:a.cache,pendingSuspenseBoundaries:a.pendingSuspenseBoundaries,transitions:a.transitions},e.updateQueue.baseState=s,e.memoizedState=s,e.flags&256){r=Vs(Error(de(423)),e),e=Bp(t,e,i,n,r);break e}else if(i!==r){r=Vs(Error(de(424)),e),e=Bp(t,e,i,n,r);break e}else for(wn=cr(e.stateNode.containerInfo.firstChild),En=e,St=!0,Yn=null,n=bg(e,null,i,n),e.child=n;n;)n.flags=n.flags&-3|4096,n=n.sibling;else{if(Os(),i===r){e=Fi(t,e,n);break e}sn(t,e,i,n)}e=e.child}return e;case 5:return Cg(e),t===null&&nd(e),i=e.type,r=e.pendingProps,s=t!==null?t.memoizedProps:null,a=r.children,Zu(i,r)?a=null:s!==null&&Zu(i,s)&&(e.flags|=32),Jg(t,e),sn(t,e,a,n),e.child;case 6:return t===null&&nd(e),null;case 13:return tx(t,e,n);case 4:return Gf(e,e.stateNode.containerInfo),i=e.pendingProps,t===null?e.child=Bs(e,null,i,n):sn(t,e,i,n),e.child;case 11:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:$n(i,r),kp(t,e,i,r,n);case 7:return sn(t,e,e.pendingProps,n),e.child;case 8:return sn(t,e,e.pendingProps.children,n),e.child;case 12:return sn(t,e,e.pendingProps.children,n),e.child;case 10:e:{if(i=e.type._context,r=e.pendingProps,s=e.memoizedProps,a=r.value,xt(Il,i._currentValue),i._currentValue=a,s!==null)if(ti(s.value,a)){if(s.children===r.children&&!hn.current){e=Fi(t,e,n);break e}}else for(s=e.child,s!==null&&(s.return=e);s!==null;){var o=s.dependencies;if(o!==null){a=s.child;for(var l=o.firstContext;l!==null;){if(l.context===i){if(s.tag===1){l=Pi(-1,n&-n),l.tag=2;var c=s.updateQueue;if(c!==null){c=c.shared;var h=c.pending;h===null?l.next=l:(l.next=h.next,h.next=l),c.pending=l}}s.lanes|=n,l=s.alternate,l!==null&&(l.lanes|=n),id(s.return,n,e),o.lanes|=n;break}l=l.next}}else if(s.tag===10)a=s.type===e.type?null:s.child;else if(s.tag===18){if(a=s.return,a===null)throw Error(de(341));a.lanes|=n,o=a.alternate,o!==null&&(o.lanes|=n),id(a,n,e),a=s.sibling}else a=s.child;if(a!==null)a.return=s;else for(a=s;a!==null;){if(a===e){a=null;break}if(s=a.sibling,s!==null){s.return=a.return,a=s;break}a=a.return}s=a}sn(t,e,r.children,n),e=e.child}return e;case 9:return r=e.type,i=e.pendingProps.children,Ps(e,n),r=Vn(r),i=i(r),e.flags|=1,sn(t,e,i,n),e.child;case 14:return i=e.type,r=$n(i,e.pendingProps),r=$n(i.type,r),Fp(t,e,i,r,n);case 15:return Zg(t,e,e.type,e.pendingProps,n);case 17:return i=e.type,r=e.pendingProps,r=e.elementType===i?r:$n(i,r),ul(t,e),e.tag=1,pn(i)?(t=!0,Pl(e)):t=!1,Ps(e,n),qg(e,i,r),sd(e,i,r,n),ld(null,e,i,!0,t,n);case 19:return nx(t,e,n);case 22:return Qg(t,e,n)}throw Error(de(156,e.tag))};function vx(t,e){return j0(t,e)}function Gy(t,e,n,i){this.tag=t,this.key=n,this.sibling=this.child=this.return=this.stateNode=this.type=this.elementType=null,this.index=0,this.ref=null,this.pendingProps=e,this.dependencies=this.memoizedState=this.updateQueue=this.memoizedProps=null,this.mode=i,this.subtreeFlags=this.flags=0,this.deletions=null,this.childLanes=this.lanes=0,this.alternate=null}function On(t,e,n,i){return new Gy(t,e,n,i)}function rh(t){return t=t.prototype,!(!t||!t.isReactComponent)}function Wy(t){if(typeof t=="function")return rh(t)?1:0;if(t!=null){if(t=t.$$typeof,t===wf)return 11;if(t===Ef)return 14}return 2}function hr(t,e){var n=t.alternate;return n===null?(n=On(t.tag,e,t.key,t.mode),n.elementType=t.elementType,n.type=t.type,n.stateNode=t.stateNode,n.alternate=t,t.alternate=n):(n.pendingProps=e,n.type=t.type,n.flags=0,n.subtreeFlags=0,n.deletions=null),n.flags=t.flags&14680064,n.childLanes=t.childLanes,n.lanes=t.lanes,n.child=t.child,n.memoizedProps=t.memoizedProps,n.memoizedState=t.memoizedState,n.updateQueue=t.updateQueue,e=t.dependencies,n.dependencies=e===null?null:{lanes:e.lanes,firstContext:e.firstContext},n.sibling=t.sibling,n.index=t.index,n.ref=t.ref,n}function hl(t,e,n,i,r,s){var a=2;if(i=t,typeof t=="function")rh(t)&&(a=1);else if(typeof t=="string")a=5;else e:switch(t){case ms:return Fr(n.children,r,s,e);case Mf:a=8,r|=8;break;case Ru:return t=On(12,n,e,r|2),t.elementType=Ru,t.lanes=s,t;case Nu:return t=On(13,n,e,r),t.elementType=Nu,t.lanes=s,t;case Pu:return t=On(19,n,e,r),t.elementType=Pu,t.lanes=s,t;case C0:return uc(n,r,s,e);default:if(typeof t=="object"&&t!==null)switch(t.$$typeof){case T0:a=10;break e;case A0:a=9;break e;case wf:a=11;break e;case Ef:a=14;break e;case Zi:a=16,i=null;break e}throw Error(de(130,t==null?t:typeof t,""))}return e=On(a,n,e,r),e.elementType=t,e.type=i,e.lanes=s,e}function Fr(t,e,n,i){return t=On(7,t,i,e),t.lanes=n,t}function uc(t,e,n,i){return t=On(22,t,i,e),t.elementType=C0,t.lanes=n,t.stateNode={isHidden:!1},t}function Xc(t,e,n){return t=On(6,t,null,e),t.lanes=n,t}function $c(t,e,n){return e=On(4,t.children!==null?t.children:[],t.key,e),e.lanes=n,e.stateNode={containerInfo:t.containerInfo,pendingChildren:null,implementation:t.implementation},e}function jy(t,e,n,i,r){this.tag=e,this.containerInfo=t,this.finishedWork=this.pingCache=this.current=this.pendingChildren=null,this.timeoutHandle=-1,this.callbackNode=this.pendingContext=this.context=null,this.callbackPriority=0,this.eventTimes=Ac(0),this.expirationTimes=Ac(-1),this.entangledLanes=this.finishedLanes=this.mutableReadLanes=this.expiredLanes=this.pingedLanes=this.suspendedLanes=this.pendingLanes=0,this.entanglements=Ac(0),this.identifierPrefix=i,this.onRecoverableError=r,this.mutableSourceEagerHydrationData=null}function sh(t,e,n,i,r,s,a,o,l){return t=new jy(t,e,n,o,l),e===1?(e=1,s===!0&&(e|=8)):e=0,s=On(3,null,null,e),t.current=s,s.stateNode=t,s.memoizedState={element:i,isDehydrated:n,cache:null,transitions:null,pendingSuspenseBoundaries:null},Hf(s),t}function Xy(t,e,n){var i=3<arguments.length&&arguments[3]!==void 0?arguments[3]:null;return{$$typeof:ps,key:i==null?null:""+i,children:t,containerInfo:e,implementation:n}}function _x(t){if(!t)return mr;t=t._reactInternals;e:{if(qr(t)!==t||t.tag!==1)throw Error(de(170));var e=t;do{switch(e.tag){case 3:e=e.stateNode.context;break e;case 1:if(pn(e.type)){e=e.stateNode.__reactInternalMemoizedMergedChildContext;break e}}e=e.return}while(e!==null);throw Error(de(171))}if(t.tag===1){var n=t.type;if(pn(n))return _g(t,n,e)}return e}function yx(t,e,n,i,r,s,a,o,l){return t=sh(n,i,!0,t,r,s,a,o,l),t.context=_x(null),n=t.current,i=an(),r=fr(n),s=Pi(i,r),s.callback=e??null,ur(n,s,r),t.current.lanes=r,io(t,r,i),mn(t,i),t}function dc(t,e,n,i){var r=e.current,s=an(),a=fr(r);return n=_x(n),e.context===null?e.context=n:e.pendingContext=n,e=Pi(s,a),e.payload={element:t},i=i===void 0?null:i,i!==null&&(e.callback=i),t=ur(r,e,a),t!==null&&(ei(t,r,a,s),ol(t,r,a)),a}function Wl(t){if(t=t.current,!t.child)return null;switch(t.child.tag){case 5:return t.child.stateNode;default:return t.child.stateNode}}function Yp(t,e){if(t=t.memoizedState,t!==null&&t.dehydrated!==null){var n=t.retryLane;t.retryLane=n!==0&&n<e?n:e}}function ah(t,e){Yp(t,e),(t=t.alternate)&&Yp(t,e)}function $y(){return null}var Sx=typeof reportError=="function"?reportError:function(t){console.error(t)};function oh(t){this._internalRoot=t}fc.prototype.render=oh.prototype.render=function(t){var e=this._internalRoot;if(e===null)throw Error(de(409));dc(t,e,null,null)};fc.prototype.unmount=oh.prototype.unmount=function(){var t=this._internalRoot;if(t!==null){this._internalRoot=null;var e=t.containerInfo;Hr(function(){dc(null,t,null,null)}),e[Ui]=null}};function fc(t){this._internalRoot=t}fc.prototype.unstable_scheduleHydration=function(t){if(t){var e=Q0();t={blockedOn:null,target:t,priority:e};for(var n=0;n<er.length&&e!==0&&e<er[n].priority;n++);er.splice(n,0,t),n===0&&eg(t)}};function lh(t){return!(!t||t.nodeType!==1&&t.nodeType!==9&&t.nodeType!==11)}function hc(t){return!(!t||t.nodeType!==1&&t.nodeType!==9&&t.nodeType!==11&&(t.nodeType!==8||t.nodeValue!==" react-mount-point-unstable "))}function Kp(){}function qy(t,e,n,i,r){if(r){if(typeof i=="function"){var s=i;i=function(){var c=Wl(a);s.call(c)}}var a=yx(e,i,t,0,null,!1,!1,"",Kp);return t._reactRootContainer=a,t[Ui]=a.current,Ha(t.nodeType===8?t.parentNode:t),Hr(),a}for(;r=t.lastChild;)t.removeChild(r);if(typeof i=="function"){var o=i;i=function(){var c=Wl(l);o.call(c)}}var l=sh(t,0,!1,null,null,!1,!1,"",Kp);return t._reactRootContainer=l,t[Ui]=l.current,Ha(t.nodeType===8?t.parentNode:t),Hr(function(){dc(e,l,n,i)}),l}function pc(t,e,n,i,r){var s=n._reactRootContainer;if(s){var a=s;if(typeof r=="function"){var o=r;r=function(){var l=Wl(a);o.call(l)}}dc(e,a,t,r)}else a=qy(n,e,t,r,i);return Wl(a)}K0=function(t){switch(t.tag){case 3:var e=t.stateNode;if(e.current.memoizedState.isDehydrated){var n=va(e.pendingLanes);n!==0&&(Af(e,n|1),mn(e,Nt()),!(ct&6)&&(Hs=Nt()+500,_r()))}break;case 13:Hr(function(){var i=ki(t,1);if(i!==null){var r=an();ei(i,t,1,r)}}),ah(t,1)}};Cf=function(t){if(t.tag===13){var e=ki(t,134217728);if(e!==null){var n=an();ei(e,t,134217728,n)}ah(t,134217728)}};Z0=function(t){if(t.tag===13){var e=fr(t),n=ki(t,e);if(n!==null){var i=an();ei(n,t,e,i)}ah(t,e)}};Q0=function(){return ft};J0=function(t,e){var n=ft;try{return ft=t,e()}finally{ft=n}};Vu=function(t,e,n){switch(e){case"input":if(Iu(t,n),e=n.name,n.type==="radio"&&e!=null){for(n=t;n.parentNode;)n=n.parentNode;for(n=n.querySelectorAll("input[name="+JSON.stringify(""+e)+'][type="radio"]'),e=0;e<n.length;e++){var i=n[e];if(i!==t&&i.form===t.form){var r=rc(i);if(!r)throw Error(de(90));N0(i),Iu(i,r)}}}break;case"textarea":L0(t,n);break;case"select":e=n.value,e!=null&&As(t,!!n.multiple,e,!1)}};B0=th;z0=Hr;var Yy={usingClientEntryPoint:!1,Events:[so,_s,rc,F0,O0,th]},oa={findFiberByHostInstance:Pr,bundleType:0,version:"18.3.1",rendererPackageName:"react-dom"},Ky={bundleType:oa.bundleType,version:oa.version,rendererPackageName:oa.rendererPackageName,rendererConfig:oa.rendererConfig,overrideHookState:null,overrideHookStateDeletePath:null,overrideHookStateRenamePath:null,overrideProps:null,overridePropsDeletePath:null,overridePropsRenamePath:null,setErrorHandler:null,setSuspenseHandler:null,scheduleUpdate:null,currentDispatcherRef:zi.ReactCurrentDispatcher,findHostInstanceByFiber:function(t){return t=G0(t),t===null?null:t.stateNode},findFiberByHostInstance:oa.findFiberByHostInstance||$y,findHostInstancesForRefresh:null,scheduleRefresh:null,scheduleRoot:null,setRefreshHandler:null,getCurrentFiber:null,reconcilerVersion:"18.3.1-next-f1338f8080-20240426"};if(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__<"u"){var Ro=__REACT_DEVTOOLS_GLOBAL_HOOK__;if(!Ro.isDisabled&&Ro.supportsFiber)try{ec=Ro.inject(Ky),pi=Ro}catch{}}Cn.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED=Yy;Cn.createPortal=function(t,e){var n=2<arguments.length&&arguments[2]!==void 0?arguments[2]:null;if(!lh(e))throw Error(de(200));return Xy(t,e,null,n)};Cn.createRoot=function(t,e){if(!lh(t))throw Error(de(299));var n=!1,i="",r=Sx;return e!=null&&(e.unstable_strictMode===!0&&(n=!0),e.identifierPrefix!==void 0&&(i=e.identifierPrefix),e.onRecoverableError!==void 0&&(r=e.onRecoverableError)),e=sh(t,1,!1,null,null,n,!1,i,r),t[Ui]=e.current,Ha(t.nodeType===8?t.parentNode:t),new oh(e)};Cn.findDOMNode=function(t){if(t==null)return null;if(t.nodeType===1)return t;var e=t._reactInternals;if(e===void 0)throw typeof t.render=="function"?Error(de(188)):(t=Object.keys(t).join(","),Error(de(268,t)));return t=G0(e),t=t===null?null:t.stateNode,t};Cn.flushSync=function(t){return Hr(t)};Cn.hydrate=function(t,e,n){if(!hc(e))throw Error(de(200));return pc(null,t,e,!0,n)};Cn.hydrateRoot=function(t,e,n){if(!lh(t))throw Error(de(405));var i=n!=null&&n.hydratedSources||null,r=!1,s="",a=Sx;if(n!=null&&(n.unstable_strictMode===!0&&(r=!0),n.identifierPrefix!==void 0&&(s=n.identifierPrefix),n.onRecoverableError!==void 0&&(a=n.onRecoverableError)),e=yx(e,null,t,1,n??null,r,!1,s,a),t[Ui]=e.current,Ha(t),i)for(t=0;t<i.length;t++)n=i[t],r=n._getVersion,r=r(n._source),e.mutableSourceEagerHydrationData==null?e.mutableSourceEagerHydrationData=[n,r]:e.mutableSourceEagerHydrationData.push(n,r);return new fc(e)};Cn.render=function(t,e,n){if(!hc(e))throw Error(de(200));return pc(null,t,e,!1,n)};Cn.unmountComponentAtNode=function(t){if(!hc(t))throw Error(de(40));return t._reactRootContainer?(Hr(function(){pc(null,null,t,!1,function(){t._reactRootContainer=null,t[Ui]=null})}),!0):!1};Cn.unstable_batchedUpdates=th;Cn.unstable_renderSubtreeIntoContainer=function(t,e,n,i){if(!hc(n))throw Error(de(200));if(t==null||t._reactInternals===void 0)throw Error(de(38));return pc(t,e,n,!1,i)};Cn.version="18.3.1-next-f1338f8080-20240426";function Mx(){if(!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__>"u"||typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE!="function"))try{__REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(Mx)}catch(t){console.error(t)}}Mx(),M0.exports=Cn;var wx=M0.exports,Zp=wx;Au.createRoot=Zp.createRoot,Au.hydrateRoot=Zp.hydrateRoot;/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */const ch="185",Zy=0,Qp=1,Qy=2,pl=1,Jy=2,ya=3,gr=0,gn=1,di=2,Li=0,Ds=1,Cr=2,Jp=3,em=4,eS=5,Rr=100,tS=101,nS=102,iS=103,rS=104,sS=200,aS=201,oS=202,lS=203,yd=204,Sd=205,cS=206,uS=207,dS=208,fS=209,hS=210,pS=211,mS=212,gS=213,xS=214,Md=0,wd=1,Ed=2,Gs=3,bd=4,Td=5,Ad=6,Cd=7,Ex=0,vS=1,_S=2,gi=0,bx=1,Tx=2,Ax=3,Cx=4,Rx=5,Nx=6,Px=7,Lx=300,Gr=301,Ws=302,qc=303,Yc=304,mc=306,Rd=1e3,Ni=1001,Nd=1002,Wt=1003,yS=1004,No=1005,Jt=1006,Kc=1007,Ir=1008,Fn=1009,Dx=1010,Ix=1011,Za=1012,uh=1013,vi=1014,fi=1015,Oi=1016,dh=1017,fh=1018,Qa=1020,Ux=35902,kx=35899,Fx=1021,Ox=1022,Zn=1023,Bi=1026,Ur=1027,Bx=1028,hh=1029,Wr=1030,ph=1031,mh=1033,ml=33776,gl=33777,xl=33778,vl=33779,Pd=35840,Ld=35841,Dd=35842,Id=35843,Ud=36196,kd=37492,Fd=37496,Od=37488,Bd=37489,jl=37490,zd=37491,Vd=37808,Hd=37809,Gd=37810,Wd=37811,jd=37812,Xd=37813,$d=37814,qd=37815,Yd=37816,Kd=37817,Zd=37818,Qd=37819,Jd=37820,ef=37821,tf=36492,nf=36494,rf=36495,sf=36283,af=36284,Xl=36285,of=36286,SS=3200,tm=0,MS=1,nr="",Dn="srgb",$l="srgb-linear",ql="linear",dt="srgb",Jr=7680,nm=519,wS=512,ES=513,bS=514,gh=515,TS=516,AS=517,xh=518,CS=519,im=35044,rm="300 es",hi=2e3,Yl=2001;function RS(t){for(let e=t.length-1;e>=0;--e)if(t[e]>=65535)return!0;return!1}function Kl(t){return document.createElementNS("http://www.w3.org/1999/xhtml",t)}function NS(){const t=Kl("canvas");return t.style.display="block",t}const sm={};function am(...t){const e="THREE."+t.shift();console.log(e,...t)}function zx(t){const e=t[0];if(typeof e=="string"&&e.startsWith("TSL:")){const n=t[1];n&&n.isStackTrace?t[0]+=" "+n.getLocation():t[1]='Stack trace not available. Enable "THREE.Node.captureStackTrace" to capture stack traces.'}return t}function We(...t){t=zx(t);const e="THREE."+t.shift();{const n=t[0];n&&n.isStackTrace?console.warn(n.getError(e)):console.warn(e,...t)}}function lt(...t){t=zx(t);const e="THREE."+t.shift();{const n=t[0];n&&n.isStackTrace?console.error(n.getError(e)):console.error(e,...t)}}function Is(...t){const e=t.join(" ");e in sm||(sm[e]=!0,We(...t))}function PS(t,e,n){return new Promise(function(i,r){function s(){switch(t.clientWaitSync(e,t.SYNC_FLUSH_COMMANDS_BIT,0)){case t.WAIT_FAILED:r();break;case t.TIMEOUT_EXPIRED:setTimeout(s,n);break;default:i()}}setTimeout(s,n)})}const LS={[Md]:wd,[Ed]:Ad,[bd]:Cd,[Gs]:Td,[wd]:Md,[Ad]:Ed,[Cd]:bd,[Td]:Gs};class Yr{addEventListener(e,n){this._listeners===void 0&&(this._listeners={});const i=this._listeners;i[e]===void 0&&(i[e]=[]),i[e].indexOf(n)===-1&&i[e].push(n)}hasEventListener(e,n){const i=this._listeners;return i===void 0?!1:i[e]!==void 0&&i[e].indexOf(n)!==-1}removeEventListener(e,n){const i=this._listeners;if(i===void 0)return;const r=i[e];if(r!==void 0){const s=r.indexOf(n);s!==-1&&r.splice(s,1)}}dispatchEvent(e){const n=this._listeners;if(n===void 0)return;const i=n[e.type];if(i!==void 0){e.target=this;const r=i.slice(0);for(let s=0,a=r.length;s<a;s++)r[s].call(this,e);e.target=null}}}const Kt=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];let om=1234567;const Pa=Math.PI/180,Ja=180/Math.PI;function Zs(){const t=Math.random()*4294967295|0,e=Math.random()*4294967295|0,n=Math.random()*4294967295|0,i=Math.random()*4294967295|0;return(Kt[t&255]+Kt[t>>8&255]+Kt[t>>16&255]+Kt[t>>24&255]+"-"+Kt[e&255]+Kt[e>>8&255]+"-"+Kt[e>>16&15|64]+Kt[e>>24&255]+"-"+Kt[n&63|128]+Kt[n>>8&255]+"-"+Kt[n>>16&255]+Kt[n>>24&255]+Kt[i&255]+Kt[i>>8&255]+Kt[i>>16&255]+Kt[i>>24&255]).toLowerCase()}function nt(t,e,n){return Math.max(e,Math.min(n,t))}function vh(t,e){return(t%e+e)%e}function DS(t,e,n,i,r){return i+(t-e)*(r-i)/(n-e)}function IS(t,e,n){return t!==e?(n-t)/(e-t):0}function La(t,e,n){return(1-n)*t+n*e}function US(t,e,n,i){return La(t,e,1-Math.exp(-n*i))}function kS(t,e=1){return e-Math.abs(vh(t,e*2)-e)}function FS(t,e,n){return t<=e?0:t>=n?1:(t=(t-e)/(n-e),t*t*(3-2*t))}function OS(t,e,n){return t<=e?0:t>=n?1:(t=(t-e)/(n-e),t*t*t*(t*(t*6-15)+10))}function BS(t,e){return t+Math.floor(Math.random()*(e-t+1))}function zS(t,e){return t+Math.random()*(e-t)}function VS(t){return t*(.5-Math.random())}function HS(t){t!==void 0&&(om=t);let e=om+=1831565813;return e=Math.imul(e^e>>>15,e|1),e^=e+Math.imul(e^e>>>7,e|61),((e^e>>>14)>>>0)/4294967296}function GS(t){return t*Pa}function WS(t){return t*Ja}function jS(t){return(t&t-1)===0&&t!==0}function XS(t){return Math.pow(2,Math.ceil(Math.log(t)/Math.LN2))}function $S(t){return Math.pow(2,Math.floor(Math.log(t)/Math.LN2))}function qS(t,e,n,i,r){const s=Math.cos,a=Math.sin,o=s(n/2),l=a(n/2),c=s((e+i)/2),h=a((e+i)/2),f=s((e-i)/2),u=a((e-i)/2),p=s((i-e)/2),g=a((i-e)/2);switch(r){case"XYX":t.set(o*h,l*f,l*u,o*c);break;case"YZY":t.set(l*u,o*h,l*f,o*c);break;case"ZXZ":t.set(l*f,l*u,o*h,o*c);break;case"XZX":t.set(o*h,l*g,l*p,o*c);break;case"YXY":t.set(l*p,o*h,l*g,o*c);break;case"ZYZ":t.set(l*g,l*p,o*h,o*c);break;default:We("MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+r)}}function hs(t,e){switch(e.constructor){case Float32Array:return t;case Uint32Array:return t/4294967295;case Uint16Array:return t/65535;case Uint8Array:return t/255;case Int32Array:return Math.max(t/2147483647,-1);case Int16Array:return Math.max(t/32767,-1);case Int8Array:return Math.max(t/127,-1);default:throw new Error("THREE.MathUtils: Invalid component type.")}}function nn(t,e){switch(e.constructor){case Float32Array:return t;case Uint32Array:return Math.round(t*4294967295);case Uint16Array:return Math.round(t*65535);case Uint8Array:return Math.round(t*255);case Int32Array:return Math.round(t*2147483647);case Int16Array:return Math.round(t*32767);case Int8Array:return Math.round(t*127);default:throw new Error("THREE.MathUtils: Invalid component type.")}}const Zc={DEG2RAD:Pa,RAD2DEG:Ja,generateUUID:Zs,clamp:nt,euclideanModulo:vh,mapLinear:DS,inverseLerp:IS,lerp:La,damp:US,pingpong:kS,smoothstep:FS,smootherstep:OS,randInt:BS,randFloat:zS,randFloatSpread:VS,seededRandom:HS,degToRad:GS,radToDeg:WS,isPowerOfTwo:jS,ceilPowerOfTwo:XS,floorPowerOfTwo:$S,setQuaternionFromProperEuler:qS,normalize:nn,denormalize:hs},Rh=class Rh{constructor(e=0,n=0){this.x=e,this.y=n}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,n){return this.x=e,this.y=n,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;default:throw new Error("THREE.Vector2: index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("THREE.Vector2: index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){const n=this.x,i=this.y,r=e.elements;return this.x=r[0]*n+r[3]*i+r[6],this.y=r[1]*n+r[4]*i+r[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,n){return this.x=nt(this.x,e.x,n.x),this.y=nt(this.y,e.y,n.y),this}clampScalar(e,n){return this.x=nt(this.x,e,n),this.y=nt(this.y,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(nt(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){const n=Math.sqrt(this.lengthSq()*e.lengthSq());if(n===0)return Math.PI/2;const i=this.dot(e)/n;return Math.acos(nt(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const n=this.x-e.x,i=this.y-e.y;return n*n+i*i}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this}rotateAround(e,n){const i=Math.cos(n),r=Math.sin(n),s=this.x-e.x,a=this.y-e.y;return this.x=s*i-a*r+e.x,this.y=s*r+a*i+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}};Rh.prototype.isVector2=!0;let at=Rh;class Qs{constructor(e=0,n=0,i=0,r=1){this.isQuaternion=!0,this._x=e,this._y=n,this._z=i,this._w=r}static slerpFlat(e,n,i,r,s,a,o){let l=i[r+0],c=i[r+1],h=i[r+2],f=i[r+3],u=s[a+0],p=s[a+1],g=s[a+2],S=s[a+3];if(f!==S||l!==u||c!==p||h!==g){let v=l*u+c*p+h*g+f*S;v<0&&(u=-u,p=-p,g=-g,S=-S,v=-v);let d=1-o;if(v<.9995){const x=Math.acos(v),y=Math.sin(x);d=Math.sin(d*x)/y,o=Math.sin(o*x)/y,l=l*d+u*o,c=c*d+p*o,h=h*d+g*o,f=f*d+S*o}else{l=l*d+u*o,c=c*d+p*o,h=h*d+g*o,f=f*d+S*o;const x=1/Math.sqrt(l*l+c*c+h*h+f*f);l*=x,c*=x,h*=x,f*=x}}e[n]=l,e[n+1]=c,e[n+2]=h,e[n+3]=f}static multiplyQuaternionsFlat(e,n,i,r,s,a){const o=i[r],l=i[r+1],c=i[r+2],h=i[r+3],f=s[a],u=s[a+1],p=s[a+2],g=s[a+3];return e[n]=o*g+h*f+l*p-c*u,e[n+1]=l*g+h*u+c*f-o*p,e[n+2]=c*g+h*p+o*u-l*f,e[n+3]=h*g-o*f-l*u-c*p,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,n,i,r){return this._x=e,this._y=n,this._z=i,this._w=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,n=!0){const i=e._x,r=e._y,s=e._z,a=e._order,o=Math.cos,l=Math.sin,c=o(i/2),h=o(r/2),f=o(s/2),u=l(i/2),p=l(r/2),g=l(s/2);switch(a){case"XYZ":this._x=u*h*f+c*p*g,this._y=c*p*f-u*h*g,this._z=c*h*g+u*p*f,this._w=c*h*f-u*p*g;break;case"YXZ":this._x=u*h*f+c*p*g,this._y=c*p*f-u*h*g,this._z=c*h*g-u*p*f,this._w=c*h*f+u*p*g;break;case"ZXY":this._x=u*h*f-c*p*g,this._y=c*p*f+u*h*g,this._z=c*h*g+u*p*f,this._w=c*h*f-u*p*g;break;case"ZYX":this._x=u*h*f-c*p*g,this._y=c*p*f+u*h*g,this._z=c*h*g-u*p*f,this._w=c*h*f+u*p*g;break;case"YZX":this._x=u*h*f+c*p*g,this._y=c*p*f+u*h*g,this._z=c*h*g-u*p*f,this._w=c*h*f-u*p*g;break;case"XZY":this._x=u*h*f-c*p*g,this._y=c*p*f-u*h*g,this._z=c*h*g+u*p*f,this._w=c*h*f+u*p*g;break;default:We("Quaternion: .setFromEuler() encountered an unknown order: "+a)}return n===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,n){const i=n/2,r=Math.sin(i);return this._x=e.x*r,this._y=e.y*r,this._z=e.z*r,this._w=Math.cos(i),this._onChangeCallback(),this}setFromRotationMatrix(e){const n=e.elements,i=n[0],r=n[4],s=n[8],a=n[1],o=n[5],l=n[9],c=n[2],h=n[6],f=n[10],u=i+o+f;if(u>0){const p=.5/Math.sqrt(u+1);this._w=.25/p,this._x=(h-l)*p,this._y=(s-c)*p,this._z=(a-r)*p}else if(i>o&&i>f){const p=2*Math.sqrt(1+i-o-f);this._w=(h-l)/p,this._x=.25*p,this._y=(r+a)/p,this._z=(s+c)/p}else if(o>f){const p=2*Math.sqrt(1+o-i-f);this._w=(s-c)/p,this._x=(r+a)/p,this._y=.25*p,this._z=(l+h)/p}else{const p=2*Math.sqrt(1+f-i-o);this._w=(a-r)/p,this._x=(s+c)/p,this._y=(l+h)/p,this._z=.25*p}return this._onChangeCallback(),this}setFromUnitVectors(e,n){let i=e.dot(n)+1;return i<1e-8?(i=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=i):(this._x=0,this._y=-e.z,this._z=e.y,this._w=i)):(this._x=e.y*n.z-e.z*n.y,this._y=e.z*n.x-e.x*n.z,this._z=e.x*n.y-e.y*n.x,this._w=i),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(nt(this.dot(e),-1,1)))}rotateTowards(e,n){const i=this.angleTo(e);if(i===0)return this;const r=Math.min(1,n/i);return this.slerp(e,r),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,n){const i=e._x,r=e._y,s=e._z,a=e._w,o=n._x,l=n._y,c=n._z,h=n._w;return this._x=i*h+a*o+r*c-s*l,this._y=r*h+a*l+s*o-i*c,this._z=s*h+a*c+i*l-r*o,this._w=a*h-i*o-r*l-s*c,this._onChangeCallback(),this}slerp(e,n){let i=e._x,r=e._y,s=e._z,a=e._w,o=this.dot(e);o<0&&(i=-i,r=-r,s=-s,a=-a,o=-o);let l=1-n;if(o<.9995){const c=Math.acos(o),h=Math.sin(c);l=Math.sin(l*c)/h,n=Math.sin(n*c)/h,this._x=this._x*l+i*n,this._y=this._y*l+r*n,this._z=this._z*l+s*n,this._w=this._w*l+a*n,this._onChangeCallback()}else this._x=this._x*l+i*n,this._y=this._y*l+r*n,this._z=this._z*l+s*n,this._w=this._w*l+a*n,this.normalize();return this}slerpQuaternions(e,n,i){return this.copy(e).slerp(n,i)}random(){const e=2*Math.PI*Math.random(),n=2*Math.PI*Math.random(),i=Math.random(),r=Math.sqrt(1-i),s=Math.sqrt(i);return this.set(r*Math.sin(e),r*Math.cos(e),s*Math.sin(n),s*Math.cos(n))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,n=0){return this._x=e[n],this._y=e[n+1],this._z=e[n+2],this._w=e[n+3],this._onChangeCallback(),this}toArray(e=[],n=0){return e[n]=this._x,e[n+1]=this._y,e[n+2]=this._z,e[n+3]=this._w,e}fromBufferAttribute(e,n){return this._x=e.getX(n),this._y=e.getY(n),this._z=e.getZ(n),this._w=e.getW(n),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}const Nh=class Nh{constructor(e=0,n=0,i=0){this.x=e,this.y=n,this.z=i}set(e,n,i){return i===void 0&&(i=this.z),this.x=e,this.y=n,this.z=i,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;case 2:this.z=n;break;default:throw new Error("THREE.Vector3: index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("THREE.Vector3: index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this.z=e.z+n.z,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this.z+=e.z*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this.z=e.z-n.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,n){return this.x=e.x*n.x,this.y=e.y*n.y,this.z=e.z*n.z,this}applyEuler(e){return this.applyQuaternion(lm.setFromEuler(e))}applyAxisAngle(e,n){return this.applyQuaternion(lm.setFromAxisAngle(e,n))}applyMatrix3(e){const n=this.x,i=this.y,r=this.z,s=e.elements;return this.x=s[0]*n+s[3]*i+s[6]*r,this.y=s[1]*n+s[4]*i+s[7]*r,this.z=s[2]*n+s[5]*i+s[8]*r,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){const n=this.x,i=this.y,r=this.z,s=e.elements,a=1/(s[3]*n+s[7]*i+s[11]*r+s[15]);return this.x=(s[0]*n+s[4]*i+s[8]*r+s[12])*a,this.y=(s[1]*n+s[5]*i+s[9]*r+s[13])*a,this.z=(s[2]*n+s[6]*i+s[10]*r+s[14])*a,this}applyQuaternion(e){const n=this.x,i=this.y,r=this.z,s=e.x,a=e.y,o=e.z,l=e.w,c=2*(a*r-o*i),h=2*(o*n-s*r),f=2*(s*i-a*n);return this.x=n+l*c+a*f-o*h,this.y=i+l*h+o*c-s*f,this.z=r+l*f+s*h-a*c,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){const n=this.x,i=this.y,r=this.z,s=e.elements;return this.x=s[0]*n+s[4]*i+s[8]*r,this.y=s[1]*n+s[5]*i+s[9]*r,this.z=s[2]*n+s[6]*i+s[10]*r,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,n){return this.x=nt(this.x,e.x,n.x),this.y=nt(this.y,e.y,n.y),this.z=nt(this.z,e.z,n.z),this}clampScalar(e,n){return this.x=nt(this.x,e,n),this.y=nt(this.y,e,n),this.z=nt(this.z,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(nt(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this.z+=(e.z-this.z)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this.z=e.z+(n.z-e.z)*i,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,n){const i=e.x,r=e.y,s=e.z,a=n.x,o=n.y,l=n.z;return this.x=r*l-s*o,this.y=s*a-i*l,this.z=i*o-r*a,this}projectOnVector(e){const n=e.lengthSq();if(n===0)return this.set(0,0,0);const i=e.dot(this)/n;return this.copy(e).multiplyScalar(i)}projectOnPlane(e){return Qc.copy(this).projectOnVector(e),this.sub(Qc)}reflect(e){return this.sub(Qc.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){const n=Math.sqrt(this.lengthSq()*e.lengthSq());if(n===0)return Math.PI/2;const i=this.dot(e)/n;return Math.acos(nt(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const n=this.x-e.x,i=this.y-e.y,r=this.z-e.z;return n*n+i*i+r*r}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,n,i){const r=Math.sin(n)*e;return this.x=r*Math.sin(i),this.y=Math.cos(n)*e,this.z=r*Math.cos(i),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,n,i){return this.x=e*Math.sin(n),this.y=i,this.z=e*Math.cos(n),this}setFromMatrixPosition(e){const n=e.elements;return this.x=n[12],this.y=n[13],this.z=n[14],this}setFromMatrixScale(e){const n=this.setFromMatrixColumn(e,0).length(),i=this.setFromMatrixColumn(e,1).length(),r=this.setFromMatrixColumn(e,2).length();return this.x=n,this.y=i,this.z=r,this}setFromMatrixColumn(e,n){return this.fromArray(e.elements,n*4)}setFromMatrix3Column(e,n){return this.fromArray(e.elements,n*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this.z=e[n+2],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e[n+2]=this.z,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this.z=e.getZ(n),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const e=Math.random()*Math.PI*2,n=Math.random()*2-1,i=Math.sqrt(1-n*n);return this.x=i*Math.cos(e),this.y=n,this.z=i*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}};Nh.prototype.isVector3=!0;let z=Nh;const Qc=new z,lm=new Qs,Ph=class Ph{constructor(e,n,i,r,s,a,o,l,c){this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,n,i,r,s,a,o,l,c)}set(e,n,i,r,s,a,o,l,c){const h=this.elements;return h[0]=e,h[1]=r,h[2]=o,h[3]=n,h[4]=s,h[5]=l,h[6]=i,h[7]=a,h[8]=c,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){const n=this.elements,i=e.elements;return n[0]=i[0],n[1]=i[1],n[2]=i[2],n[3]=i[3],n[4]=i[4],n[5]=i[5],n[6]=i[6],n[7]=i[7],n[8]=i[8],this}extractBasis(e,n,i){return e.setFromMatrix3Column(this,0),n.setFromMatrix3Column(this,1),i.setFromMatrix3Column(this,2),this}setFromMatrix4(e){const n=e.elements;return this.set(n[0],n[4],n[8],n[1],n[5],n[9],n[2],n[6],n[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,n){const i=e.elements,r=n.elements,s=this.elements,a=i[0],o=i[3],l=i[6],c=i[1],h=i[4],f=i[7],u=i[2],p=i[5],g=i[8],S=r[0],v=r[3],d=r[6],x=r[1],y=r[4],M=r[7],E=r[2],b=r[5],C=r[8];return s[0]=a*S+o*x+l*E,s[3]=a*v+o*y+l*b,s[6]=a*d+o*M+l*C,s[1]=c*S+h*x+f*E,s[4]=c*v+h*y+f*b,s[7]=c*d+h*M+f*C,s[2]=u*S+p*x+g*E,s[5]=u*v+p*y+g*b,s[8]=u*d+p*M+g*C,this}multiplyScalar(e){const n=this.elements;return n[0]*=e,n[3]*=e,n[6]*=e,n[1]*=e,n[4]*=e,n[7]*=e,n[2]*=e,n[5]*=e,n[8]*=e,this}determinant(){const e=this.elements,n=e[0],i=e[1],r=e[2],s=e[3],a=e[4],o=e[5],l=e[6],c=e[7],h=e[8];return n*a*h-n*o*c-i*s*h+i*o*l+r*s*c-r*a*l}invert(){const e=this.elements,n=e[0],i=e[1],r=e[2],s=e[3],a=e[4],o=e[5],l=e[6],c=e[7],h=e[8],f=h*a-o*c,u=o*l-h*s,p=c*s-a*l,g=n*f+i*u+r*p;if(g===0)return this.set(0,0,0,0,0,0,0,0,0);const S=1/g;return e[0]=f*S,e[1]=(r*c-h*i)*S,e[2]=(o*i-r*a)*S,e[3]=u*S,e[4]=(h*n-r*l)*S,e[5]=(r*s-o*n)*S,e[6]=p*S,e[7]=(i*l-c*n)*S,e[8]=(a*n-i*s)*S,this}transpose(){let e;const n=this.elements;return e=n[1],n[1]=n[3],n[3]=e,e=n[2],n[2]=n[6],n[6]=e,e=n[5],n[5]=n[7],n[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){const n=this.elements;return e[0]=n[0],e[1]=n[3],e[2]=n[6],e[3]=n[1],e[4]=n[4],e[5]=n[7],e[6]=n[2],e[7]=n[5],e[8]=n[8],this}setUvTransform(e,n,i,r,s,a,o){const l=Math.cos(s),c=Math.sin(s);return this.set(i*l,i*c,-i*(l*a+c*o)+a+e,-r*c,r*l,-r*(-c*a+l*o)+o+n,0,0,1),this}scale(e,n){return Is("Matrix3: .scale() is deprecated. Use .makeScale() instead."),this.premultiply(Jc.makeScale(e,n)),this}rotate(e){return Is("Matrix3: .rotate() is deprecated. Use .makeRotation() instead."),this.premultiply(Jc.makeRotation(-e)),this}translate(e,n){return Is("Matrix3: .translate() is deprecated. Use .makeTranslation() instead."),this.premultiply(Jc.makeTranslation(e,n)),this}makeTranslation(e,n){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,n,0,0,1),this}makeRotation(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,-i,0,i,n,0,0,0,1),this}makeScale(e,n){return this.set(e,0,0,0,n,0,0,0,1),this}equals(e){const n=this.elements,i=e.elements;for(let r=0;r<9;r++)if(n[r]!==i[r])return!1;return!0}fromArray(e,n=0){for(let i=0;i<9;i++)this.elements[i]=e[i+n];return this}toArray(e=[],n=0){const i=this.elements;return e[n]=i[0],e[n+1]=i[1],e[n+2]=i[2],e[n+3]=i[3],e[n+4]=i[4],e[n+5]=i[5],e[n+6]=i[6],e[n+7]=i[7],e[n+8]=i[8],e}clone(){return new this.constructor().fromArray(this.elements)}};Ph.prototype.isMatrix3=!0;let $e=Ph;const Jc=new $e,cm=new $e().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),um=new $e().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function YS(){const t={enabled:!0,workingColorSpace:$l,spaces:{},convert:function(r,s,a){return this.enabled===!1||s===a||!s||!a||(this.spaces[s].transfer===dt&&(r.r=Di(r.r),r.g=Di(r.g),r.b=Di(r.b)),this.spaces[s].primaries!==this.spaces[a].primaries&&(r.applyMatrix3(this.spaces[s].toXYZ),r.applyMatrix3(this.spaces[a].fromXYZ)),this.spaces[a].transfer===dt&&(r.r=Us(r.r),r.g=Us(r.g),r.b=Us(r.b))),r},workingToColorSpace:function(r,s){return this.convert(r,this.workingColorSpace,s)},colorSpaceToWorking:function(r,s){return this.convert(r,s,this.workingColorSpace)},getPrimaries:function(r){return this.spaces[r].primaries},getTransfer:function(r){return r===nr?ql:this.spaces[r].transfer},getToneMappingMode:function(r){return this.spaces[r].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(r,s=this.workingColorSpace){return r.fromArray(this.spaces[s].luminanceCoefficients)},define:function(r){Object.assign(this.spaces,r)},_getMatrix:function(r,s,a){return r.copy(this.spaces[s].toXYZ).multiply(this.spaces[a].fromXYZ)},_getDrawingBufferColorSpace:function(r){return this.spaces[r].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(r=this.workingColorSpace){return this.spaces[r].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(r,s){return Is("ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),t.workingToColorSpace(r,s)},toWorkingColorSpace:function(r,s){return Is("ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),t.colorSpaceToWorking(r,s)}},e=[.64,.33,.3,.6,.15,.06],n=[.2126,.7152,.0722],i=[.3127,.329];return t.define({[$l]:{primaries:e,whitePoint:i,transfer:ql,toXYZ:cm,fromXYZ:um,luminanceCoefficients:n,workingColorSpaceConfig:{unpackColorSpace:Dn},outputColorSpaceConfig:{drawingBufferColorSpace:Dn}},[Dn]:{primaries:e,whitePoint:i,transfer:dt,toXYZ:cm,fromXYZ:um,luminanceCoefficients:n,outputColorSpaceConfig:{drawingBufferColorSpace:Dn}}}),t}const st=YS();function Di(t){return t<.04045?t*.0773993808:Math.pow(t*.9478672986+.0521327014,2.4)}function Us(t){return t<.0031308?t*12.92:1.055*Math.pow(t,.41666)-.055}let es;class KS{static getDataURL(e,n="image/png"){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let i;if(e instanceof HTMLCanvasElement)i=e;else{es===void 0&&(es=Kl("canvas")),es.width=e.width,es.height=e.height;const r=es.getContext("2d");e instanceof ImageData?r.putImageData(e,0,0):r.drawImage(e,0,0,e.width,e.height),i=es}return i.toDataURL(n)}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){const n=Kl("canvas");n.width=e.width,n.height=e.height;const i=n.getContext("2d");i.drawImage(e,0,0,e.width,e.height);const r=i.getImageData(0,0,e.width,e.height),s=r.data;for(let a=0;a<s.length;a++)s[a]=Di(s[a]/255)*255;return i.putImageData(r,0,0),n}else if(e.data){const n=e.data.slice(0);for(let i=0;i<n.length;i++)n instanceof Uint8Array||n instanceof Uint8ClampedArray?n[i]=Math.floor(Di(n[i]/255)*255):n[i]=Di(n[i]);return{data:n,width:e.width,height:e.height}}else return We("ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}}let ZS=0;class _h{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:ZS++}),this.uuid=Zs(),this.data=e,this.dataReady=!0,this.version=0}getSize(e){const n=this.data;return typeof HTMLVideoElement<"u"&&n instanceof HTMLVideoElement?e.set(n.videoWidth,n.videoHeight,0):typeof VideoFrame<"u"&&n instanceof VideoFrame?e.set(n.displayWidth,n.displayHeight,0):n!==null?e.set(n.width,n.height,n.depth||0):e.set(0,0,0),e}set needsUpdate(e){e===!0&&this.version++}toJSON(e){const n=e===void 0||typeof e=="string";if(!n&&e.images[this.uuid]!==void 0)return e.images[this.uuid];const i={uuid:this.uuid,url:""},r=this.data;if(r!==null){let s;if(Array.isArray(r)){s=[];for(let a=0,o=r.length;a<o;a++)r[a].isDataTexture?s.push(eu(r[a].image)):s.push(eu(r[a]))}else s=eu(r);i.url=s}return n||(e.images[this.uuid]=i),i}}function eu(t){return typeof HTMLImageElement<"u"&&t instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&t instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&t instanceof ImageBitmap?KS.getDataURL(t):t.data?{data:Array.from(t.data),width:t.width,height:t.height,type:t.data.constructor.name}:(We("Texture: Unable to serialize Texture."),{})}let QS=0;const tu=new z;class on extends Yr{constructor(e=on.DEFAULT_IMAGE,n=on.DEFAULT_MAPPING,i=Ni,r=Ni,s=Jt,a=Ir,o=Zn,l=Fn,c=on.DEFAULT_ANISOTROPY,h=nr){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:QS++}),this.uuid=Zs(),this.name="",this.source=new _h(e),this.mipmaps=[],this.mapping=n,this.channel=0,this.wrapS=i,this.wrapT=r,this.magFilter=s,this.minFilter=a,this.anisotropy=c,this.format=o,this.internalFormat=null,this.type=l,this.offset=new at(0,0),this.repeat=new at(1,1),this.center=new at(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new $e,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(e&&e.depth&&e.depth>1),this.pmremVersion=0,this.normalized=!1}get width(){return this.source.getSize(tu).x}get height(){return this.source.getSize(tu).y}get depth(){return this.source.getSize(tu).z}get image(){return this.source.data}set image(e){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(e,n){this.updateRanges.push({start:e,count:n})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.normalized=e.normalized,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.renderTarget=e.renderTarget,this.isRenderTargetTexture=e.isRenderTargetTexture,this.isArrayTexture=e.isArrayTexture,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}setValues(e){for(const n in e){const i=e[n];if(i===void 0){We(`Texture.setValues(): parameter '${n}' has value of undefined.`);continue}const r=this[n];if(r===void 0){We(`Texture.setValues(): property '${n}' does not exist.`);continue}r&&i&&r.isVector2&&i.isVector2||r&&i&&r.isVector3&&i.isVector3||r&&i&&r.isMatrix3&&i.isMatrix3?r.copy(i):this[n]=i}}toJSON(e){const n=e===void 0||typeof e=="string";if(!n&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];const i={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,normalized:this.normalized,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(i.userData=this.userData),n||(e.textures[this.uuid]=i),i}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==Lx)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case Rd:e.x=e.x-Math.floor(e.x);break;case Ni:e.x=e.x<0?0:1;break;case Nd:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case Rd:e.y=e.y-Math.floor(e.y);break;case Ni:e.y=e.y<0?0:1;break;case Nd:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}}on.DEFAULT_IMAGE=null;on.DEFAULT_MAPPING=Lx;on.DEFAULT_ANISOTROPY=1;const Lh=class Lh{constructor(e=0,n=0,i=0,r=1){this.x=e,this.y=n,this.z=i,this.w=r}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,n,i,r){return this.x=e,this.y=n,this.z=i,this.w=r,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;case 2:this.z=n;break;case 3:this.w=n;break;default:throw new Error("THREE.Vector4: index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("THREE.Vector4: index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this.z=e.z+n.z,this.w=e.w+n.w,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this.z+=e.z*n,this.w+=e.w*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this.z=e.z-n.z,this.w=e.w-n.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){const n=this.x,i=this.y,r=this.z,s=this.w,a=e.elements;return this.x=a[0]*n+a[4]*i+a[8]*r+a[12]*s,this.y=a[1]*n+a[5]*i+a[9]*r+a[13]*s,this.z=a[2]*n+a[6]*i+a[10]*r+a[14]*s,this.w=a[3]*n+a[7]*i+a[11]*r+a[15]*s,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);const n=Math.sqrt(1-e.w*e.w);return n<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/n,this.y=e.y/n,this.z=e.z/n),this}setAxisAngleFromRotationMatrix(e){let n,i,r,s;const l=e.elements,c=l[0],h=l[4],f=l[8],u=l[1],p=l[5],g=l[9],S=l[2],v=l[6],d=l[10];if(Math.abs(h-u)<.01&&Math.abs(f-S)<.01&&Math.abs(g-v)<.01){if(Math.abs(h+u)<.1&&Math.abs(f+S)<.1&&Math.abs(g+v)<.1&&Math.abs(c+p+d-3)<.1)return this.set(1,0,0,0),this;n=Math.PI;const y=(c+1)/2,M=(p+1)/2,E=(d+1)/2,b=(h+u)/4,C=(f+S)/4,_=(g+v)/4;return y>M&&y>E?y<.01?(i=0,r=.707106781,s=.707106781):(i=Math.sqrt(y),r=b/i,s=C/i):M>E?M<.01?(i=.707106781,r=0,s=.707106781):(r=Math.sqrt(M),i=b/r,s=_/r):E<.01?(i=.707106781,r=.707106781,s=0):(s=Math.sqrt(E),i=C/s,r=_/s),this.set(i,r,s,n),this}let x=Math.sqrt((v-g)*(v-g)+(f-S)*(f-S)+(u-h)*(u-h));return Math.abs(x)<.001&&(x=1),this.x=(v-g)/x,this.y=(f-S)/x,this.z=(u-h)/x,this.w=Math.acos((c+p+d-1)/2),this}setFromMatrixPosition(e){const n=e.elements;return this.x=n[12],this.y=n[13],this.z=n[14],this.w=n[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,n){return this.x=nt(this.x,e.x,n.x),this.y=nt(this.y,e.y,n.y),this.z=nt(this.z,e.z,n.z),this.w=nt(this.w,e.w,n.w),this}clampScalar(e,n){return this.x=nt(this.x,e,n),this.y=nt(this.y,e,n),this.z=nt(this.z,e,n),this.w=nt(this.w,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(nt(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this.z+=(e.z-this.z)*n,this.w+=(e.w-this.w)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this.z=e.z+(n.z-e.z)*i,this.w=e.w+(n.w-e.w)*i,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this.z=e[n+2],this.w=e[n+3],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e[n+2]=this.z,e[n+3]=this.w,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this.z=e.getZ(n),this.w=e.getW(n),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}};Lh.prototype.isVector4=!0;let At=Lh;class JS extends Yr{constructor(e=1,n=1,i={}){super(),i=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Jt,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1,useArrayDepthTexture:!1},i),this.isRenderTarget=!0,this.width=e,this.height=n,this.depth=i.depth,this.scissor=new At(0,0,e,n),this.scissorTest=!1,this.viewport=new At(0,0,e,n),this.textures=[];const r={width:e,height:n,depth:i.depth},s=new on(r),a=i.count;for(let o=0;o<a;o++)this.textures[o]=s.clone(),this.textures[o].isRenderTargetTexture=!0,this.textures[o].renderTarget=this;this._setTextureOptions(i),this.depthBuffer=i.depthBuffer,this.stencilBuffer=i.stencilBuffer,this.resolveDepthBuffer=i.resolveDepthBuffer,this.resolveStencilBuffer=i.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=i.depthTexture,this.samples=i.samples,this.multiview=i.multiview,this.useArrayDepthTexture=i.useArrayDepthTexture}_setTextureOptions(e={}){const n={minFilter:Jt,generateMipmaps:!1,flipY:!1,internalFormat:null};e.mapping!==void 0&&(n.mapping=e.mapping),e.wrapS!==void 0&&(n.wrapS=e.wrapS),e.wrapT!==void 0&&(n.wrapT=e.wrapT),e.wrapR!==void 0&&(n.wrapR=e.wrapR),e.magFilter!==void 0&&(n.magFilter=e.magFilter),e.minFilter!==void 0&&(n.minFilter=e.minFilter),e.format!==void 0&&(n.format=e.format),e.type!==void 0&&(n.type=e.type),e.anisotropy!==void 0&&(n.anisotropy=e.anisotropy),e.colorSpace!==void 0&&(n.colorSpace=e.colorSpace),e.flipY!==void 0&&(n.flipY=e.flipY),e.generateMipmaps!==void 0&&(n.generateMipmaps=e.generateMipmaps),e.internalFormat!==void 0&&(n.internalFormat=e.internalFormat);for(let i=0;i<this.textures.length;i++)this.textures[i].setValues(n)}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}set depthTexture(e){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),e!==null&&(e.renderTarget=this),this._depthTexture=e}get depthTexture(){return this._depthTexture}setSize(e,n,i=1){if(this.width!==e||this.height!==n||this.depth!==i){this.width=e,this.height=n,this.depth=i;for(let r=0,s=this.textures.length;r<s;r++)this.textures[r].image.width=e,this.textures[r].image.height=n,this.textures[r].image.depth=i,this.textures[r].isData3DTexture!==!0&&(this.textures[r].isArrayTexture=this.textures[r].image.depth>1);this.dispose()}this.viewport.set(0,0,e,n),this.scissor.set(0,0,e,n)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let n=0,i=e.textures.length;n<i;n++){this.textures[n]=e.textures[n].clone(),this.textures[n].isRenderTargetTexture=!0,this.textures[n].renderTarget=this;const r=Object.assign({},e.textures[n].image);this.textures[n].source=new _h(r)}return this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this.multiview=e.multiview,this.useArrayDepthTexture=e.useArrayDepthTexture,this}dispose(){this.dispatchEvent({type:"dispose"})}}class xi extends JS{constructor(e=1,n=1,i={}){super(e,n,i),this.isWebGLRenderTarget=!0}}class Vx extends on{constructor(e=null,n=1,i=1,r=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:n,height:i,depth:r},this.magFilter=Wt,this.minFilter=Wt,this.wrapR=Ni,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}}class e1 extends on{constructor(e=null,n=1,i=1,r=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:n,height:i,depth:r},this.magFilter=Wt,this.minFilter=Wt,this.wrapR=Ni,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}const Ql=class Ql{constructor(e,n,i,r,s,a,o,l,c,h,f,u,p,g,S,v){this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,n,i,r,s,a,o,l,c,h,f,u,p,g,S,v)}set(e,n,i,r,s,a,o,l,c,h,f,u,p,g,S,v){const d=this.elements;return d[0]=e,d[4]=n,d[8]=i,d[12]=r,d[1]=s,d[5]=a,d[9]=o,d[13]=l,d[2]=c,d[6]=h,d[10]=f,d[14]=u,d[3]=p,d[7]=g,d[11]=S,d[15]=v,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new Ql().fromArray(this.elements)}copy(e){const n=this.elements,i=e.elements;return n[0]=i[0],n[1]=i[1],n[2]=i[2],n[3]=i[3],n[4]=i[4],n[5]=i[5],n[6]=i[6],n[7]=i[7],n[8]=i[8],n[9]=i[9],n[10]=i[10],n[11]=i[11],n[12]=i[12],n[13]=i[13],n[14]=i[14],n[15]=i[15],this}copyPosition(e){const n=this.elements,i=e.elements;return n[12]=i[12],n[13]=i[13],n[14]=i[14],this}setFromMatrix3(e){const n=e.elements;return this.set(n[0],n[3],n[6],0,n[1],n[4],n[7],0,n[2],n[5],n[8],0,0,0,0,1),this}extractBasis(e,n,i){return this.determinantAffine()===0?(e.set(1,0,0),n.set(0,1,0),i.set(0,0,1),this):(e.setFromMatrixColumn(this,0),n.setFromMatrixColumn(this,1),i.setFromMatrixColumn(this,2),this)}makeBasis(e,n,i){return this.set(e.x,n.x,i.x,0,e.y,n.y,i.y,0,e.z,n.z,i.z,0,0,0,0,1),this}extractRotation(e){if(e.determinantAffine()===0)return this.identity();const n=this.elements,i=e.elements,r=1/ts.setFromMatrixColumn(e,0).length(),s=1/ts.setFromMatrixColumn(e,1).length(),a=1/ts.setFromMatrixColumn(e,2).length();return n[0]=i[0]*r,n[1]=i[1]*r,n[2]=i[2]*r,n[3]=0,n[4]=i[4]*s,n[5]=i[5]*s,n[6]=i[6]*s,n[7]=0,n[8]=i[8]*a,n[9]=i[9]*a,n[10]=i[10]*a,n[11]=0,n[12]=0,n[13]=0,n[14]=0,n[15]=1,this}makeRotationFromEuler(e){const n=this.elements,i=e.x,r=e.y,s=e.z,a=Math.cos(i),o=Math.sin(i),l=Math.cos(r),c=Math.sin(r),h=Math.cos(s),f=Math.sin(s);if(e.order==="XYZ"){const u=a*h,p=a*f,g=o*h,S=o*f;n[0]=l*h,n[4]=-l*f,n[8]=c,n[1]=p+g*c,n[5]=u-S*c,n[9]=-o*l,n[2]=S-u*c,n[6]=g+p*c,n[10]=a*l}else if(e.order==="YXZ"){const u=l*h,p=l*f,g=c*h,S=c*f;n[0]=u+S*o,n[4]=g*o-p,n[8]=a*c,n[1]=a*f,n[5]=a*h,n[9]=-o,n[2]=p*o-g,n[6]=S+u*o,n[10]=a*l}else if(e.order==="ZXY"){const u=l*h,p=l*f,g=c*h,S=c*f;n[0]=u-S*o,n[4]=-a*f,n[8]=g+p*o,n[1]=p+g*o,n[5]=a*h,n[9]=S-u*o,n[2]=-a*c,n[6]=o,n[10]=a*l}else if(e.order==="ZYX"){const u=a*h,p=a*f,g=o*h,S=o*f;n[0]=l*h,n[4]=g*c-p,n[8]=u*c+S,n[1]=l*f,n[5]=S*c+u,n[9]=p*c-g,n[2]=-c,n[6]=o*l,n[10]=a*l}else if(e.order==="YZX"){const u=a*l,p=a*c,g=o*l,S=o*c;n[0]=l*h,n[4]=S-u*f,n[8]=g*f+p,n[1]=f,n[5]=a*h,n[9]=-o*h,n[2]=-c*h,n[6]=p*f+g,n[10]=u-S*f}else if(e.order==="XZY"){const u=a*l,p=a*c,g=o*l,S=o*c;n[0]=l*h,n[4]=-f,n[8]=c*h,n[1]=u*f+S,n[5]=a*h,n[9]=p*f-g,n[2]=g*f-p,n[6]=o*h,n[10]=S*f+u}return n[3]=0,n[7]=0,n[11]=0,n[12]=0,n[13]=0,n[14]=0,n[15]=1,this}makeRotationFromQuaternion(e){return this.compose(t1,e,n1)}lookAt(e,n,i){const r=this.elements;return _n.subVectors(e,n),_n.lengthSq()===0&&(_n.z=1),_n.normalize(),ji.crossVectors(i,_n),ji.lengthSq()===0&&(Math.abs(i.z)===1?_n.x+=1e-4:_n.z+=1e-4,_n.normalize(),ji.crossVectors(i,_n)),ji.normalize(),Po.crossVectors(_n,ji),r[0]=ji.x,r[4]=Po.x,r[8]=_n.x,r[1]=ji.y,r[5]=Po.y,r[9]=_n.y,r[2]=ji.z,r[6]=Po.z,r[10]=_n.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,n){const i=e.elements,r=n.elements,s=this.elements,a=i[0],o=i[4],l=i[8],c=i[12],h=i[1],f=i[5],u=i[9],p=i[13],g=i[2],S=i[6],v=i[10],d=i[14],x=i[3],y=i[7],M=i[11],E=i[15],b=r[0],C=r[4],_=r[8],R=r[12],L=r[1],T=r[5],D=r[9],V=r[13],G=r[2],k=r[6],Z=r[10],B=r[14],U=r[3],q=r[7],ne=r[11],ce=r[15];return s[0]=a*b+o*L+l*G+c*U,s[4]=a*C+o*T+l*k+c*q,s[8]=a*_+o*D+l*Z+c*ne,s[12]=a*R+o*V+l*B+c*ce,s[1]=h*b+f*L+u*G+p*U,s[5]=h*C+f*T+u*k+p*q,s[9]=h*_+f*D+u*Z+p*ne,s[13]=h*R+f*V+u*B+p*ce,s[2]=g*b+S*L+v*G+d*U,s[6]=g*C+S*T+v*k+d*q,s[10]=g*_+S*D+v*Z+d*ne,s[14]=g*R+S*V+v*B+d*ce,s[3]=x*b+y*L+M*G+E*U,s[7]=x*C+y*T+M*k+E*q,s[11]=x*_+y*D+M*Z+E*ne,s[15]=x*R+y*V+M*B+E*ce,this}multiplyScalar(e){const n=this.elements;return n[0]*=e,n[4]*=e,n[8]*=e,n[12]*=e,n[1]*=e,n[5]*=e,n[9]*=e,n[13]*=e,n[2]*=e,n[6]*=e,n[10]*=e,n[14]*=e,n[3]*=e,n[7]*=e,n[11]*=e,n[15]*=e,this}determinant(){const e=this.elements,n=e[0],i=e[4],r=e[8],s=e[12],a=e[1],o=e[5],l=e[9],c=e[13],h=e[2],f=e[6],u=e[10],p=e[14],g=e[3],S=e[7],v=e[11],d=e[15],x=l*p-c*u,y=o*p-c*f,M=o*u-l*f,E=a*p-c*h,b=a*u-l*h,C=a*f-o*h;return n*(S*x-v*y+d*M)-i*(g*x-v*E+d*b)+r*(g*y-S*E+d*C)-s*(g*M-S*b+v*C)}determinantAffine(){const e=this.elements,n=e[0],i=e[4],r=e[8],s=e[1],a=e[5],o=e[9],l=e[2],c=e[6],h=e[10];return n*(a*h-o*c)-i*(s*h-o*l)+r*(s*c-a*l)}transpose(){const e=this.elements;let n;return n=e[1],e[1]=e[4],e[4]=n,n=e[2],e[2]=e[8],e[8]=n,n=e[6],e[6]=e[9],e[9]=n,n=e[3],e[3]=e[12],e[12]=n,n=e[7],e[7]=e[13],e[13]=n,n=e[11],e[11]=e[14],e[14]=n,this}setPosition(e,n,i){const r=this.elements;return e.isVector3?(r[12]=e.x,r[13]=e.y,r[14]=e.z):(r[12]=e,r[13]=n,r[14]=i),this}invert(){const e=this.elements,n=e[0],i=e[1],r=e[2],s=e[3],a=e[4],o=e[5],l=e[6],c=e[7],h=e[8],f=e[9],u=e[10],p=e[11],g=e[12],S=e[13],v=e[14],d=e[15],x=n*o-i*a,y=n*l-r*a,M=n*c-s*a,E=i*l-r*o,b=i*c-s*o,C=r*c-s*l,_=h*S-f*g,R=h*v-u*g,L=h*d-p*g,T=f*v-u*S,D=f*d-p*S,V=u*d-p*v,G=x*V-y*D+M*T+E*L-b*R+C*_;if(G===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const k=1/G;return e[0]=(o*V-l*D+c*T)*k,e[1]=(r*D-i*V-s*T)*k,e[2]=(S*C-v*b+d*E)*k,e[3]=(u*b-f*C-p*E)*k,e[4]=(l*L-a*V-c*R)*k,e[5]=(n*V-r*L+s*R)*k,e[6]=(v*M-g*C-d*y)*k,e[7]=(h*C-u*M+p*y)*k,e[8]=(a*D-o*L+c*_)*k,e[9]=(i*L-n*D-s*_)*k,e[10]=(g*b-S*M+d*x)*k,e[11]=(f*M-h*b-p*x)*k,e[12]=(o*R-a*T-l*_)*k,e[13]=(n*T-i*R+r*_)*k,e[14]=(S*y-g*E-v*x)*k,e[15]=(h*E-f*y+u*x)*k,this}scale(e){const n=this.elements,i=e.x,r=e.y,s=e.z;return n[0]*=i,n[4]*=r,n[8]*=s,n[1]*=i,n[5]*=r,n[9]*=s,n[2]*=i,n[6]*=r,n[10]*=s,n[3]*=i,n[7]*=r,n[11]*=s,this}getMaxScaleOnAxis(){const e=this.elements,n=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],i=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],r=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(n,i,r))}makeTranslation(e,n,i){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,n,0,0,1,i,0,0,0,1),this}makeRotationX(e){const n=Math.cos(e),i=Math.sin(e);return this.set(1,0,0,0,0,n,-i,0,0,i,n,0,0,0,0,1),this}makeRotationY(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,0,i,0,0,1,0,0,-i,0,n,0,0,0,0,1),this}makeRotationZ(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,-i,0,0,i,n,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,n){const i=Math.cos(n),r=Math.sin(n),s=1-i,a=e.x,o=e.y,l=e.z,c=s*a,h=s*o;return this.set(c*a+i,c*o-r*l,c*l+r*o,0,c*o+r*l,h*o+i,h*l-r*a,0,c*l-r*o,h*l+r*a,s*l*l+i,0,0,0,0,1),this}makeScale(e,n,i){return this.set(e,0,0,0,0,n,0,0,0,0,i,0,0,0,0,1),this}makeShear(e,n,i,r,s,a){return this.set(1,i,s,0,e,1,a,0,n,r,1,0,0,0,0,1),this}compose(e,n,i){const r=this.elements,s=n._x,a=n._y,o=n._z,l=n._w,c=s+s,h=a+a,f=o+o,u=s*c,p=s*h,g=s*f,S=a*h,v=a*f,d=o*f,x=l*c,y=l*h,M=l*f,E=i.x,b=i.y,C=i.z;return r[0]=(1-(S+d))*E,r[1]=(p+M)*E,r[2]=(g-y)*E,r[3]=0,r[4]=(p-M)*b,r[5]=(1-(u+d))*b,r[6]=(v+x)*b,r[7]=0,r[8]=(g+y)*C,r[9]=(v-x)*C,r[10]=(1-(u+S))*C,r[11]=0,r[12]=e.x,r[13]=e.y,r[14]=e.z,r[15]=1,this}decompose(e,n,i){const r=this.elements;e.x=r[12],e.y=r[13],e.z=r[14];const s=this.determinantAffine();if(s===0)return i.set(1,1,1),n.identity(),this;let a=ts.set(r[0],r[1],r[2]).length();const o=ts.set(r[4],r[5],r[6]).length(),l=ts.set(r[8],r[9],r[10]).length();s<0&&(a=-a),Wn.copy(this);const c=1/a,h=1/o,f=1/l;return Wn.elements[0]*=c,Wn.elements[1]*=c,Wn.elements[2]*=c,Wn.elements[4]*=h,Wn.elements[5]*=h,Wn.elements[6]*=h,Wn.elements[8]*=f,Wn.elements[9]*=f,Wn.elements[10]*=f,n.setFromRotationMatrix(Wn),i.x=a,i.y=o,i.z=l,this}makePerspective(e,n,i,r,s,a,o=hi,l=!1){const c=this.elements,h=2*s/(n-e),f=2*s/(i-r),u=(n+e)/(n-e),p=(i+r)/(i-r);let g,S;if(l)g=s/(a-s),S=a*s/(a-s);else if(o===hi)g=-(a+s)/(a-s),S=-2*a*s/(a-s);else if(o===Yl)g=-a/(a-s),S=-a*s/(a-s);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+o);return c[0]=h,c[4]=0,c[8]=u,c[12]=0,c[1]=0,c[5]=f,c[9]=p,c[13]=0,c[2]=0,c[6]=0,c[10]=g,c[14]=S,c[3]=0,c[7]=0,c[11]=-1,c[15]=0,this}makeOrthographic(e,n,i,r,s,a,o=hi,l=!1){const c=this.elements,h=2/(n-e),f=2/(i-r),u=-(n+e)/(n-e),p=-(i+r)/(i-r);let g,S;if(l)g=1/(a-s),S=a/(a-s);else if(o===hi)g=-2/(a-s),S=-(a+s)/(a-s);else if(o===Yl)g=-1/(a-s),S=-s/(a-s);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+o);return c[0]=h,c[4]=0,c[8]=0,c[12]=u,c[1]=0,c[5]=f,c[9]=0,c[13]=p,c[2]=0,c[6]=0,c[10]=g,c[14]=S,c[3]=0,c[7]=0,c[11]=0,c[15]=1,this}equals(e){const n=this.elements,i=e.elements;for(let r=0;r<16;r++)if(n[r]!==i[r])return!1;return!0}fromArray(e,n=0){for(let i=0;i<16;i++)this.elements[i]=e[i+n];return this}toArray(e=[],n=0){const i=this.elements;return e[n]=i[0],e[n+1]=i[1],e[n+2]=i[2],e[n+3]=i[3],e[n+4]=i[4],e[n+5]=i[5],e[n+6]=i[6],e[n+7]=i[7],e[n+8]=i[8],e[n+9]=i[9],e[n+10]=i[10],e[n+11]=i[11],e[n+12]=i[12],e[n+13]=i[13],e[n+14]=i[14],e[n+15]=i[15],e}};Ql.prototype.isMatrix4=!0;let Pt=Ql;const ts=new z,Wn=new Pt,t1=new z(0,0,0),n1=new z(1,1,1),ji=new z,Po=new z,_n=new z,dm=new Pt,fm=new Qs;class jr{constructor(e=0,n=0,i=0,r=jr.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=n,this._z=i,this._order=r}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,n,i,r=this._order){return this._x=e,this._y=n,this._z=i,this._order=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,n=this._order,i=!0){const r=e.elements,s=r[0],a=r[4],o=r[8],l=r[1],c=r[5],h=r[9],f=r[2],u=r[6],p=r[10];switch(n){case"XYZ":this._y=Math.asin(nt(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(-h,p),this._z=Math.atan2(-a,s)):(this._x=Math.atan2(u,c),this._z=0);break;case"YXZ":this._x=Math.asin(-nt(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(o,p),this._z=Math.atan2(l,c)):(this._y=Math.atan2(-f,s),this._z=0);break;case"ZXY":this._x=Math.asin(nt(u,-1,1)),Math.abs(u)<.9999999?(this._y=Math.atan2(-f,p),this._z=Math.atan2(-a,c)):(this._y=0,this._z=Math.atan2(l,s));break;case"ZYX":this._y=Math.asin(-nt(f,-1,1)),Math.abs(f)<.9999999?(this._x=Math.atan2(u,p),this._z=Math.atan2(l,s)):(this._x=0,this._z=Math.atan2(-a,c));break;case"YZX":this._z=Math.asin(nt(l,-1,1)),Math.abs(l)<.9999999?(this._x=Math.atan2(-h,c),this._y=Math.atan2(-f,s)):(this._x=0,this._y=Math.atan2(o,p));break;case"XZY":this._z=Math.asin(-nt(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(u,c),this._y=Math.atan2(o,s)):(this._x=Math.atan2(-h,p),this._y=0);break;default:We("Euler: .setFromRotationMatrix() encountered an unknown order: "+n)}return this._order=n,i===!0&&this._onChangeCallback(),this}setFromQuaternion(e,n,i){return dm.makeRotationFromQuaternion(e),this.setFromRotationMatrix(dm,n,i)}setFromVector3(e,n=this._order){return this.set(e.x,e.y,e.z,n)}reorder(e){return fm.setFromEuler(this),this.setFromQuaternion(fm,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],n=0){return e[n]=this._x,e[n+1]=this._y,e[n+2]=this._z,e[n+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}jr.DEFAULT_ORDER="XYZ";class Hx{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}}let i1=0;const hm=new z,ns=new Qs,Si=new Pt,Lo=new z,la=new z,r1=new z,s1=new Qs,pm=new z(1,0,0),mm=new z(0,1,0),gm=new z(0,0,1),xm={type:"added"},a1={type:"removed"},is={type:"childadded",child:null},nu={type:"childremoved",child:null};class xn extends Yr{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:i1++}),this.uuid=Zs(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=xn.DEFAULT_UP.clone();const e=new z,n=new jr,i=new Qs,r=new z(1,1,1);function s(){i.setFromEuler(n,!1)}function a(){n.setFromQuaternion(i,void 0,!1)}n._onChange(s),i._onChange(a),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:n},quaternion:{configurable:!0,enumerable:!0,value:i},scale:{configurable:!0,enumerable:!0,value:r},modelViewMatrix:{value:new Pt},normalMatrix:{value:new $e}}),this.matrix=new Pt,this.matrixWorld=new Pt,this.matrixAutoUpdate=xn.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=xn.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new Hx,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.static=!1,this.userData={},this.pivot=null}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,n){this.quaternion.setFromAxisAngle(e,n)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,n){return ns.setFromAxisAngle(e,n),this.quaternion.multiply(ns),this}rotateOnWorldAxis(e,n){return ns.setFromAxisAngle(e,n),this.quaternion.premultiply(ns),this}rotateX(e){return this.rotateOnAxis(pm,e)}rotateY(e){return this.rotateOnAxis(mm,e)}rotateZ(e){return this.rotateOnAxis(gm,e)}translateOnAxis(e,n){return hm.copy(e).applyQuaternion(this.quaternion),this.position.add(hm.multiplyScalar(n)),this}translateX(e){return this.translateOnAxis(pm,e)}translateY(e){return this.translateOnAxis(mm,e)}translateZ(e){return this.translateOnAxis(gm,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(Si.copy(this.matrixWorld).invert())}lookAt(e,n,i){e.isVector3?Lo.copy(e):Lo.set(e,n,i);const r=this.parent;this.updateWorldMatrix(!0,!1),la.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?Si.lookAt(la,Lo,this.up):Si.lookAt(Lo,la,this.up),this.quaternion.setFromRotationMatrix(Si),r&&(Si.extractRotation(r.matrixWorld),ns.setFromRotationMatrix(Si),this.quaternion.premultiply(ns.invert()))}add(e){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.add(arguments[n]);return this}return e===this?(lt("Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(xm),is.child=e,this.dispatchEvent(is),is.child=null):lt("Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let i=0;i<arguments.length;i++)this.remove(arguments[i]);return this}const n=this.children.indexOf(e);return n!==-1&&(e.parent=null,this.children.splice(n,1),e.dispatchEvent(a1),nu.child=e,this.dispatchEvent(nu),nu.child=null),this}removeFromParent(){const e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),Si.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),Si.multiply(e.parent.matrixWorld)),e.applyMatrix4(Si),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(xm),is.child=e,this.dispatchEvent(is),is.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,n){if(this[e]===n)return this;for(let i=0,r=this.children.length;i<r;i++){const a=this.children[i].getObjectByProperty(e,n);if(a!==void 0)return a}}getObjectsByProperty(e,n,i=[]){this[e]===n&&i.push(this);const r=this.children;for(let s=0,a=r.length;s<a;s++)r[s].getObjectsByProperty(e,n,i);return i}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(la,e,r1),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(la,s1,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);const n=this.matrixWorld.elements;return e.set(n[8],n[9],n[10]).normalize()}raycast(){}traverse(e){e(this);const n=this.children;for(let i=0,r=n.length;i<r;i++)n[i].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);const n=this.children;for(let i=0,r=n.length;i<r;i++)n[i].traverseVisible(e)}traverseAncestors(e){const n=this.parent;n!==null&&(e(n),n.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale);const e=this.pivot;if(e!==null){const n=e.x,i=e.y,r=e.z,s=this.matrix.elements;s[12]+=n-s[0]*n-s[4]*i-s[8]*r,s[13]+=i-s[1]*n-s[5]*i-s[9]*r,s[14]+=r-s[2]*n-s[6]*i-s[10]*r}this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);const n=this.children;for(let i=0,r=n.length;i<r;i++)n[i].updateMatrixWorld(e)}updateWorldMatrix(e,n,i=!1){const r=this.parent;if(e===!0&&r!==null&&r.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||i)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,i=!0),n===!0){const s=this.children;for(let a=0,o=s.length;a<o;a++)s[a].updateWorldMatrix(!1,!0,i)}}toJSON(e){const n=e===void 0||typeof e=="string",i={};n&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},i.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});const r={};r.uuid=this.uuid,r.type=this.type,this.name!==""&&(r.name=this.name),this.castShadow===!0&&(r.castShadow=!0),this.receiveShadow===!0&&(r.receiveShadow=!0),this.visible===!1&&(r.visible=!1),this.frustumCulled===!1&&(r.frustumCulled=!1),this.renderOrder!==0&&(r.renderOrder=this.renderOrder),this.static!==!1&&(r.static=this.static),Object.keys(this.userData).length>0&&(r.userData=this.userData),r.layers=this.layers.mask,r.matrix=this.matrix.toArray(),r.up=this.up.toArray(),this.pivot!==null&&(r.pivot=this.pivot.toArray()),this.matrixAutoUpdate===!1&&(r.matrixAutoUpdate=!1),this.morphTargetDictionary!==void 0&&(r.morphTargetDictionary=Object.assign({},this.morphTargetDictionary)),this.morphTargetInfluences!==void 0&&(r.morphTargetInfluences=this.morphTargetInfluences.slice()),this.isInstancedMesh&&(r.type="InstancedMesh",r.count=this.count,r.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(r.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(r.type="BatchedMesh",r.perObjectFrustumCulled=this.perObjectFrustumCulled,r.sortObjects=this.sortObjects,r.drawRanges=this._drawRanges,r.reservedRanges=this._reservedRanges,r.geometryInfo=this._geometryInfo.map(o=>({...o,boundingBox:o.boundingBox?o.boundingBox.toJSON():void 0,boundingSphere:o.boundingSphere?o.boundingSphere.toJSON():void 0})),r.instanceInfo=this._instanceInfo.map(o=>({...o})),r.availableInstanceIds=this._availableInstanceIds.slice(),r.availableGeometryIds=this._availableGeometryIds.slice(),r.nextIndexStart=this._nextIndexStart,r.nextVertexStart=this._nextVertexStart,r.geometryCount=this._geometryCount,r.maxInstanceCount=this._maxInstanceCount,r.maxVertexCount=this._maxVertexCount,r.maxIndexCount=this._maxIndexCount,r.geometryInitialized=this._geometryInitialized,r.matricesTexture=this._matricesTexture.toJSON(e),r.indirectTexture=this._indirectTexture.toJSON(e),this._colorsTexture!==null&&(r.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(r.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(r.boundingBox=this.boundingBox.toJSON()));function s(o,l){return o[l.uuid]===void 0&&(o[l.uuid]=l.toJSON(e)),l.uuid}if(this.isScene)this.background&&(this.background.isColor?r.background=this.background.toJSON():this.background.isTexture&&(r.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(r.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){r.geometry=s(e.geometries,this.geometry);const o=this.geometry.parameters;if(o!==void 0&&o.shapes!==void 0){const l=o.shapes;if(Array.isArray(l))for(let c=0,h=l.length;c<h;c++){const f=l[c];s(e.shapes,f)}else s(e.shapes,l)}}if(this.isSkinnedMesh&&(r.bindMode=this.bindMode,r.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(s(e.skeletons,this.skeleton),r.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const o=[];for(let l=0,c=this.material.length;l<c;l++)o.push(s(e.materials,this.material[l]));r.material=o}else r.material=s(e.materials,this.material);if(this.children.length>0){r.children=[];for(let o=0;o<this.children.length;o++)r.children.push(this.children[o].toJSON(e).object)}if(this.animations.length>0){r.animations=[];for(let o=0;o<this.animations.length;o++){const l=this.animations[o];r.animations.push(s(e.animations,l))}}if(n){const o=a(e.geometries),l=a(e.materials),c=a(e.textures),h=a(e.images),f=a(e.shapes),u=a(e.skeletons),p=a(e.animations),g=a(e.nodes);o.length>0&&(i.geometries=o),l.length>0&&(i.materials=l),c.length>0&&(i.textures=c),h.length>0&&(i.images=h),f.length>0&&(i.shapes=f),u.length>0&&(i.skeletons=u),p.length>0&&(i.animations=p),g.length>0&&(i.nodes=g)}return i.object=r,i;function a(o){const l=[];for(const c in o){const h=o[c];delete h.metadata,l.push(h)}return l}}clone(e){return new this.constructor().copy(this,e)}copy(e,n=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.pivot=e.pivot!==null?e.pivot.clone():null,this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.static=e.static,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),n===!0)for(let i=0;i<e.children.length;i++){const r=e.children[i];this.add(r.clone())}return this}}xn.DEFAULT_UP=new z(0,1,0);xn.DEFAULT_MATRIX_AUTO_UPDATE=!0;xn.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;class Do extends xn{constructor(){super(),this.isGroup=!0,this.type="Group"}}const o1={type:"move"};class iu{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new Do,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new Do,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new z,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new z),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new Do,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new z,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new z,this._grip.eventsEnabled=!1),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){const n=this._hand;if(n)for(const i of e.hand.values())this._getHandJoint(n,i)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,n,i){let r=null,s=null,a=null;const o=this._targetRay,l=this._grip,c=this._hand;if(e&&n.session.visibilityState!=="visible-blurred"){if(c&&e.hand){a=!0;for(const S of e.hand.values()){const v=n.getJointPose(S,i),d=this._getHandJoint(c,S);v!==null&&(d.matrix.fromArray(v.transform.matrix),d.matrix.decompose(d.position,d.rotation,d.scale),d.matrixWorldNeedsUpdate=!0,d.jointRadius=v.radius),d.visible=v!==null}const h=c.joints["index-finger-tip"],f=c.joints["thumb-tip"],u=h.position.distanceTo(f.position),p=.02,g=.005;c.inputState.pinching&&u>p+g?(c.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!c.inputState.pinching&&u<=p-g&&(c.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else l!==null&&e.gripSpace&&(s=n.getPose(e.gripSpace,i),s!==null&&(l.matrix.fromArray(s.transform.matrix),l.matrix.decompose(l.position,l.rotation,l.scale),l.matrixWorldNeedsUpdate=!0,s.linearVelocity?(l.hasLinearVelocity=!0,l.linearVelocity.copy(s.linearVelocity)):l.hasLinearVelocity=!1,s.angularVelocity?(l.hasAngularVelocity=!0,l.angularVelocity.copy(s.angularVelocity)):l.hasAngularVelocity=!1,l.eventsEnabled&&l.dispatchEvent({type:"gripUpdated",data:e,target:this})));o!==null&&(r=n.getPose(e.targetRaySpace,i),r===null&&s!==null&&(r=s),r!==null&&(o.matrix.fromArray(r.transform.matrix),o.matrix.decompose(o.position,o.rotation,o.scale),o.matrixWorldNeedsUpdate=!0,r.linearVelocity?(o.hasLinearVelocity=!0,o.linearVelocity.copy(r.linearVelocity)):o.hasLinearVelocity=!1,r.angularVelocity?(o.hasAngularVelocity=!0,o.angularVelocity.copy(r.angularVelocity)):o.hasAngularVelocity=!1,this.dispatchEvent(o1)))}return o!==null&&(o.visible=r!==null),l!==null&&(l.visible=s!==null),c!==null&&(c.visible=a!==null),this}_getHandJoint(e,n){if(e.joints[n.jointName]===void 0){const i=new Do;i.matrixAutoUpdate=!1,i.visible=!1,e.joints[n.jointName]=i,e.add(i)}return e.joints[n.jointName]}}const Gx={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},Xi={h:0,s:0,l:0},Io={h:0,s:0,l:0};function ru(t,e,n){return n<0&&(n+=1),n>1&&(n-=1),n<1/6?t+(e-t)*6*n:n<1/2?e:n<2/3?t+(e-t)*6*(2/3-n):t}class Je{constructor(e,n,i){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,n,i)}set(e,n,i){if(n===void 0&&i===void 0){const r=e;r&&r.isColor?this.copy(r):typeof r=="number"?this.setHex(r):typeof r=="string"&&this.setStyle(r)}else this.setRGB(e,n,i);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,n=Dn){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,st.colorSpaceToWorking(this,n),this}setRGB(e,n,i,r=st.workingColorSpace){return this.r=e,this.g=n,this.b=i,st.colorSpaceToWorking(this,r),this}setHSL(e,n,i,r=st.workingColorSpace){if(e=vh(e,1),n=nt(n,0,1),i=nt(i,0,1),n===0)this.r=this.g=this.b=i;else{const s=i<=.5?i*(1+n):i+n-i*n,a=2*i-s;this.r=ru(a,s,e+1/3),this.g=ru(a,s,e),this.b=ru(a,s,e-1/3)}return st.colorSpaceToWorking(this,r),this}setStyle(e,n=Dn){function i(s){s!==void 0&&parseFloat(s)<1&&We("Color: Alpha component of "+e+" will be ignored.")}let r;if(r=/^(\w+)\(([^\)]*)\)/.exec(e)){let s;const a=r[1],o=r[2];switch(a){case"rgb":case"rgba":if(s=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setRGB(Math.min(255,parseInt(s[1],10))/255,Math.min(255,parseInt(s[2],10))/255,Math.min(255,parseInt(s[3],10))/255,n);if(s=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setRGB(Math.min(100,parseInt(s[1],10))/100,Math.min(100,parseInt(s[2],10))/100,Math.min(100,parseInt(s[3],10))/100,n);break;case"hsl":case"hsla":if(s=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setHSL(parseFloat(s[1])/360,parseFloat(s[2])/100,parseFloat(s[3])/100,n);break;default:We("Color: Unknown color model "+e)}}else if(r=/^\#([A-Fa-f\d]+)$/.exec(e)){const s=r[1],a=s.length;if(a===3)return this.setRGB(parseInt(s.charAt(0),16)/15,parseInt(s.charAt(1),16)/15,parseInt(s.charAt(2),16)/15,n);if(a===6)return this.setHex(parseInt(s,16),n);We("Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,n);return this}setColorName(e,n=Dn){const i=Gx[e.toLowerCase()];return i!==void 0?this.setHex(i,n):We("Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=Di(e.r),this.g=Di(e.g),this.b=Di(e.b),this}copyLinearToSRGB(e){return this.r=Us(e.r),this.g=Us(e.g),this.b=Us(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=Dn){return st.workingToColorSpace(Zt.copy(this),e),Math.round(nt(Zt.r*255,0,255))*65536+Math.round(nt(Zt.g*255,0,255))*256+Math.round(nt(Zt.b*255,0,255))}getHexString(e=Dn){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,n=st.workingColorSpace){st.workingToColorSpace(Zt.copy(this),n);const i=Zt.r,r=Zt.g,s=Zt.b,a=Math.max(i,r,s),o=Math.min(i,r,s);let l,c;const h=(o+a)/2;if(o===a)l=0,c=0;else{const f=a-o;switch(c=h<=.5?f/(a+o):f/(2-a-o),a){case i:l=(r-s)/f+(r<s?6:0);break;case r:l=(s-i)/f+2;break;case s:l=(i-r)/f+4;break}l/=6}return e.h=l,e.s=c,e.l=h,e}getRGB(e,n=st.workingColorSpace){return st.workingToColorSpace(Zt.copy(this),n),e.r=Zt.r,e.g=Zt.g,e.b=Zt.b,e}getStyle(e=Dn){st.workingToColorSpace(Zt.copy(this),e);const n=Zt.r,i=Zt.g,r=Zt.b;return e!==Dn?`color(${e} ${n.toFixed(3)} ${i.toFixed(3)} ${r.toFixed(3)})`:`rgb(${Math.round(n*255)},${Math.round(i*255)},${Math.round(r*255)})`}offsetHSL(e,n,i){return this.getHSL(Xi),this.setHSL(Xi.h+e,Xi.s+n,Xi.l+i)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,n){return this.r=e.r+n.r,this.g=e.g+n.g,this.b=e.b+n.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,n){return this.r+=(e.r-this.r)*n,this.g+=(e.g-this.g)*n,this.b+=(e.b-this.b)*n,this}lerpColors(e,n,i){return this.r=e.r+(n.r-e.r)*i,this.g=e.g+(n.g-e.g)*i,this.b=e.b+(n.b-e.b)*i,this}lerpHSL(e,n){this.getHSL(Xi),e.getHSL(Io);const i=La(Xi.h,Io.h,n),r=La(Xi.s,Io.s,n),s=La(Xi.l,Io.l,n);return this.setHSL(i,r,s),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){const n=this.r,i=this.g,r=this.b,s=e.elements;return this.r=s[0]*n+s[3]*i+s[6]*r,this.g=s[1]*n+s[4]*i+s[7]*r,this.b=s[2]*n+s[5]*i+s[8]*r,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,n=0){return this.r=e[n],this.g=e[n+1],this.b=e[n+2],this}toArray(e=[],n=0){return e[n]=this.r,e[n+1]=this.g,e[n+2]=this.b,e}fromBufferAttribute(e,n){return this.r=e.getX(n),this.g=e.getY(n),this.b=e.getZ(n),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const Zt=new Je;Je.NAMES=Gx;class l1 extends xn{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new jr,this.environmentIntensity=1,this.environmentRotation=new jr,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,n){return super.copy(e,n),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){const n=super.toJSON(e);return this.fog!==null&&(n.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(n.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(n.object.backgroundIntensity=this.backgroundIntensity),n.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(n.object.environmentIntensity=this.environmentIntensity),n.object.environmentRotation=this.environmentRotation.toArray(),n}}const jn=new z,Mi=new z,su=new z,wi=new z,rs=new z,ss=new z,vm=new z,au=new z,ou=new z,lu=new z,cu=new At,uu=new At,du=new At;class Kn{constructor(e=new z,n=new z,i=new z){this.a=e,this.b=n,this.c=i}static getNormal(e,n,i,r){r.subVectors(i,n),jn.subVectors(e,n),r.cross(jn);const s=r.lengthSq();return s>0?r.multiplyScalar(1/Math.sqrt(s)):r.set(0,0,0)}static getBarycoord(e,n,i,r,s){jn.subVectors(r,n),Mi.subVectors(i,n),su.subVectors(e,n);const a=jn.dot(jn),o=jn.dot(Mi),l=jn.dot(su),c=Mi.dot(Mi),h=Mi.dot(su),f=a*c-o*o;if(f===0)return s.set(0,0,0),null;const u=1/f,p=(c*l-o*h)*u,g=(a*h-o*l)*u;return s.set(1-p-g,g,p)}static containsPoint(e,n,i,r){return this.getBarycoord(e,n,i,r,wi)===null?!1:wi.x>=0&&wi.y>=0&&wi.x+wi.y<=1}static getInterpolation(e,n,i,r,s,a,o,l){return this.getBarycoord(e,n,i,r,wi)===null?(l.x=0,l.y=0,"z"in l&&(l.z=0),"w"in l&&(l.w=0),null):(l.setScalar(0),l.addScaledVector(s,wi.x),l.addScaledVector(a,wi.y),l.addScaledVector(o,wi.z),l)}static getInterpolatedAttribute(e,n,i,r,s,a){return cu.setScalar(0),uu.setScalar(0),du.setScalar(0),cu.fromBufferAttribute(e,n),uu.fromBufferAttribute(e,i),du.fromBufferAttribute(e,r),a.setScalar(0),a.addScaledVector(cu,s.x),a.addScaledVector(uu,s.y),a.addScaledVector(du,s.z),a}static isFrontFacing(e,n,i,r){return jn.subVectors(i,n),Mi.subVectors(e,n),jn.cross(Mi).dot(r)<0}set(e,n,i){return this.a.copy(e),this.b.copy(n),this.c.copy(i),this}setFromPointsAndIndices(e,n,i,r){return this.a.copy(e[n]),this.b.copy(e[i]),this.c.copy(e[r]),this}setFromAttributeAndIndices(e,n,i,r){return this.a.fromBufferAttribute(e,n),this.b.fromBufferAttribute(e,i),this.c.fromBufferAttribute(e,r),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return jn.subVectors(this.c,this.b),Mi.subVectors(this.a,this.b),jn.cross(Mi).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return Kn.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,n){return Kn.getBarycoord(e,this.a,this.b,this.c,n)}getInterpolation(e,n,i,r,s){return Kn.getInterpolation(e,this.a,this.b,this.c,n,i,r,s)}containsPoint(e){return Kn.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return Kn.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,n){const i=this.a,r=this.b,s=this.c;let a,o;rs.subVectors(r,i),ss.subVectors(s,i),au.subVectors(e,i);const l=rs.dot(au),c=ss.dot(au);if(l<=0&&c<=0)return n.copy(i);ou.subVectors(e,r);const h=rs.dot(ou),f=ss.dot(ou);if(h>=0&&f<=h)return n.copy(r);const u=l*f-h*c;if(u<=0&&l>=0&&h<=0)return a=l/(l-h),n.copy(i).addScaledVector(rs,a);lu.subVectors(e,s);const p=rs.dot(lu),g=ss.dot(lu);if(g>=0&&p<=g)return n.copy(s);const S=p*c-l*g;if(S<=0&&c>=0&&g<=0)return o=c/(c-g),n.copy(i).addScaledVector(ss,o);const v=h*g-p*f;if(v<=0&&f-h>=0&&p-g>=0)return vm.subVectors(s,r),o=(f-h)/(f-h+(p-g)),n.copy(r).addScaledVector(vm,o);const d=1/(v+S+u);return a=S*d,o=u*d,n.copy(i).addScaledVector(rs,a).addScaledVector(ss,o)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}}class oo{constructor(e=new z(1/0,1/0,1/0),n=new z(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=n}set(e,n){return this.min.copy(e),this.max.copy(n),this}setFromArray(e){this.makeEmpty();for(let n=0,i=e.length;n<i;n+=3)this.expandByPoint(Xn.fromArray(e,n));return this}setFromBufferAttribute(e){this.makeEmpty();for(let n=0,i=e.count;n<i;n++)this.expandByPoint(Xn.fromBufferAttribute(e,n));return this}setFromPoints(e){this.makeEmpty();for(let n=0,i=e.length;n<i;n++)this.expandByPoint(e[n]);return this}setFromCenterAndSize(e,n){const i=Xn.copy(n).multiplyScalar(.5);return this.min.copy(e).sub(i),this.max.copy(e).add(i),this}setFromObject(e,n=!1){return this.makeEmpty(),this.expandByObject(e,n)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,n=!1){e.updateWorldMatrix(!1,!1);const i=e.geometry;if(i!==void 0){const s=i.getAttribute("position");if(n===!0&&s!==void 0&&e.isInstancedMesh!==!0)for(let a=0,o=s.count;a<o;a++)e.isMesh===!0?e.getVertexPosition(a,Xn):Xn.fromBufferAttribute(s,a),Xn.applyMatrix4(e.matrixWorld),this.expandByPoint(Xn);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),Uo.copy(e.boundingBox)):(i.boundingBox===null&&i.computeBoundingBox(),Uo.copy(i.boundingBox)),Uo.applyMatrix4(e.matrixWorld),this.union(Uo)}const r=e.children;for(let s=0,a=r.length;s<a;s++)this.expandByObject(r[s],n);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,n){return n.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,Xn),Xn.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let n,i;return e.normal.x>0?(n=e.normal.x*this.min.x,i=e.normal.x*this.max.x):(n=e.normal.x*this.max.x,i=e.normal.x*this.min.x),e.normal.y>0?(n+=e.normal.y*this.min.y,i+=e.normal.y*this.max.y):(n+=e.normal.y*this.max.y,i+=e.normal.y*this.min.y),e.normal.z>0?(n+=e.normal.z*this.min.z,i+=e.normal.z*this.max.z):(n+=e.normal.z*this.max.z,i+=e.normal.z*this.min.z),n<=-e.constant&&i>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(ca),ko.subVectors(this.max,ca),as.subVectors(e.a,ca),os.subVectors(e.b,ca),ls.subVectors(e.c,ca),$i.subVectors(os,as),qi.subVectors(ls,os),Sr.subVectors(as,ls);let n=[0,-$i.z,$i.y,0,-qi.z,qi.y,0,-Sr.z,Sr.y,$i.z,0,-$i.x,qi.z,0,-qi.x,Sr.z,0,-Sr.x,-$i.y,$i.x,0,-qi.y,qi.x,0,-Sr.y,Sr.x,0];return!fu(n,as,os,ls,ko)||(n=[1,0,0,0,1,0,0,0,1],!fu(n,as,os,ls,ko))?!1:(Fo.crossVectors($i,qi),n=[Fo.x,Fo.y,Fo.z],fu(n,as,os,ls,ko))}clampPoint(e,n){return n.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,Xn).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(Xn).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(Ei[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),Ei[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),Ei[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),Ei[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),Ei[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),Ei[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),Ei[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),Ei[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(Ei),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(e){return this.min.fromArray(e.min),this.max.fromArray(e.max),this}}const Ei=[new z,new z,new z,new z,new z,new z,new z,new z],Xn=new z,Uo=new oo,as=new z,os=new z,ls=new z,$i=new z,qi=new z,Sr=new z,ca=new z,ko=new z,Fo=new z,Mr=new z;function fu(t,e,n,i,r){for(let s=0,a=t.length-3;s<=a;s+=3){Mr.fromArray(t,s);const o=r.x*Math.abs(Mr.x)+r.y*Math.abs(Mr.y)+r.z*Math.abs(Mr.z),l=e.dot(Mr),c=n.dot(Mr),h=i.dot(Mr);if(Math.max(-Math.max(l,c,h),Math.min(l,c,h))>o)return!1}return!0}const Lt=new z,Oo=new at;let c1=0;class bn extends Yr{constructor(e,n,i=!1){if(super(),Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:c1++}),this.name="",this.array=e,this.itemSize=n,this.count=e!==void 0?e.length/n:0,this.normalized=i,this.usage=im,this.updateRanges=[],this.gpuType=fi,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,n){this.updateRanges.push({start:e,count:n})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,n,i){e*=this.itemSize,i*=n.itemSize;for(let r=0,s=this.itemSize;r<s;r++)this.array[e+r]=n.array[i+r];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let n=0,i=this.count;n<i;n++)Oo.fromBufferAttribute(this,n),Oo.applyMatrix3(e),this.setXY(n,Oo.x,Oo.y);else if(this.itemSize===3)for(let n=0,i=this.count;n<i;n++)Lt.fromBufferAttribute(this,n),Lt.applyMatrix3(e),this.setXYZ(n,Lt.x,Lt.y,Lt.z);return this}applyMatrix4(e){for(let n=0,i=this.count;n<i;n++)Lt.fromBufferAttribute(this,n),Lt.applyMatrix4(e),this.setXYZ(n,Lt.x,Lt.y,Lt.z);return this}applyNormalMatrix(e){for(let n=0,i=this.count;n<i;n++)Lt.fromBufferAttribute(this,n),Lt.applyNormalMatrix(e),this.setXYZ(n,Lt.x,Lt.y,Lt.z);return this}transformDirection(e){for(let n=0,i=this.count;n<i;n++)Lt.fromBufferAttribute(this,n),Lt.transformDirection(e),this.setXYZ(n,Lt.x,Lt.y,Lt.z);return this}set(e,n=0){return this.array.set(e,n),this}getComponent(e,n){let i=this.array[e*this.itemSize+n];return this.normalized&&(i=hs(i,this.array)),i}setComponent(e,n,i){return this.normalized&&(i=nn(i,this.array)),this.array[e*this.itemSize+n]=i,this}getX(e){let n=this.array[e*this.itemSize];return this.normalized&&(n=hs(n,this.array)),n}setX(e,n){return this.normalized&&(n=nn(n,this.array)),this.array[e*this.itemSize]=n,this}getY(e){let n=this.array[e*this.itemSize+1];return this.normalized&&(n=hs(n,this.array)),n}setY(e,n){return this.normalized&&(n=nn(n,this.array)),this.array[e*this.itemSize+1]=n,this}getZ(e){let n=this.array[e*this.itemSize+2];return this.normalized&&(n=hs(n,this.array)),n}setZ(e,n){return this.normalized&&(n=nn(n,this.array)),this.array[e*this.itemSize+2]=n,this}getW(e){let n=this.array[e*this.itemSize+3];return this.normalized&&(n=hs(n,this.array)),n}setW(e,n){return this.normalized&&(n=nn(n,this.array)),this.array[e*this.itemSize+3]=n,this}setXY(e,n,i){return e*=this.itemSize,this.normalized&&(n=nn(n,this.array),i=nn(i,this.array)),this.array[e+0]=n,this.array[e+1]=i,this}setXYZ(e,n,i,r){return e*=this.itemSize,this.normalized&&(n=nn(n,this.array),i=nn(i,this.array),r=nn(r,this.array)),this.array[e+0]=n,this.array[e+1]=i,this.array[e+2]=r,this}setXYZW(e,n,i,r,s){return e*=this.itemSize,this.normalized&&(n=nn(n,this.array),i=nn(i,this.array),r=nn(r,this.array),s=nn(s,this.array)),this.array[e+0]=n,this.array[e+1]=i,this.array[e+2]=r,this.array[e+3]=s,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==im&&(e.usage=this.usage),e}dispose(){this.dispatchEvent({type:"dispose"})}}class Wx extends bn{constructor(e,n,i){super(new Uint16Array(e),n,i)}}class jx extends bn{constructor(e,n,i){super(new Uint32Array(e),n,i)}}class Ht extends bn{constructor(e,n,i){super(new Float32Array(e),n,i)}}const u1=new oo,ua=new z,hu=new z;class gc{constructor(e=new z,n=-1){this.isSphere=!0,this.center=e,this.radius=n}set(e,n){return this.center.copy(e),this.radius=n,this}setFromPoints(e,n){const i=this.center;n!==void 0?i.copy(n):u1.setFromPoints(e).getCenter(i);let r=0;for(let s=0,a=e.length;s<a;s++)r=Math.max(r,i.distanceToSquared(e[s]));return this.radius=Math.sqrt(r),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){const n=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=n*n}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,n){const i=this.center.distanceToSquared(e);return n.copy(e),i>this.radius*this.radius&&(n.sub(this.center).normalize(),n.multiplyScalar(this.radius).add(this.center)),n}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;ua.subVectors(e,this.center);const n=ua.lengthSq();if(n>this.radius*this.radius){const i=Math.sqrt(n),r=(i-this.radius)*.5;this.center.addScaledVector(ua,r/i),this.radius+=r}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(hu.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(ua.copy(e.center).add(hu)),this.expandByPoint(ua.copy(e.center).sub(hu))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(e){return this.radius=e.radius,this.center.fromArray(e.center),this}}let d1=0;const Ln=new Pt,pu=new xn,cs=new z,yn=new oo,da=new oo,Bt=new z;class ln extends Yr{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:d1++}),this.uuid=Zs(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.indirectOffset=0,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={},this._transformed=!1}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(RS(e)?jx:Wx)(e,1):this.index=e,this}setIndirect(e,n=0){return this.indirect=e,this.indirectOffset=n,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,n){return this.attributes[e]=n,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,n,i=0){this.groups.push({start:e,count:n,materialIndex:i})}clearGroups(){this.groups=[]}setDrawRange(e,n){this.drawRange.start=e,this.drawRange.count=n}applyMatrix4(e){const n=this.attributes.position;n!==void 0&&(n.applyMatrix4(e),n.needsUpdate=!0);const i=this.attributes.normal;if(i!==void 0){const s=new $e().getNormalMatrix(e);i.applyNormalMatrix(s),i.needsUpdate=!0}const r=this.attributes.tangent;return r!==void 0&&(r.transformDirection(e),r.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this._transformed=!0,this}applyQuaternion(e){return Ln.makeRotationFromQuaternion(e),this.applyMatrix4(Ln),this}rotateX(e){return Ln.makeRotationX(e),this.applyMatrix4(Ln),this}rotateY(e){return Ln.makeRotationY(e),this.applyMatrix4(Ln),this}rotateZ(e){return Ln.makeRotationZ(e),this.applyMatrix4(Ln),this}translate(e,n,i){return Ln.makeTranslation(e,n,i),this.applyMatrix4(Ln),this}scale(e,n,i){return Ln.makeScale(e,n,i),this.applyMatrix4(Ln),this}lookAt(e){return pu.lookAt(e),pu.updateMatrix(),this.applyMatrix4(pu.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(cs).negate(),this.translate(cs.x,cs.y,cs.z),this}setFromPoints(e){const n=this.getAttribute("position");if(n===void 0){const i=[];for(let r=0,s=e.length;r<s;r++){const a=e[r];i.push(a.x,a.y,a.z||0)}this.setAttribute("position",new Ht(i,3))}else{const i=Math.min(e.length,n.count);for(let r=0;r<i;r++){const s=e[r];n.setXYZ(r,s.x,s.y,s.z||0)}e.length>n.count&&We("BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),n.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new oo);const e=this.attributes.position,n=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){lt("BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new z(-1/0,-1/0,-1/0),new z(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),n)for(let i=0,r=n.length;i<r;i++){const s=n[i];yn.setFromBufferAttribute(s),this.morphTargetsRelative?(Bt.addVectors(this.boundingBox.min,yn.min),this.boundingBox.expandByPoint(Bt),Bt.addVectors(this.boundingBox.max,yn.max),this.boundingBox.expandByPoint(Bt)):(this.boundingBox.expandByPoint(yn.min),this.boundingBox.expandByPoint(yn.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&lt('BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new gc);const e=this.attributes.position,n=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){lt("BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new z,1/0);return}if(e){const i=this.boundingSphere.center;if(yn.setFromBufferAttribute(e),n)for(let s=0,a=n.length;s<a;s++){const o=n[s];da.setFromBufferAttribute(o),this.morphTargetsRelative?(Bt.addVectors(yn.min,da.min),yn.expandByPoint(Bt),Bt.addVectors(yn.max,da.max),yn.expandByPoint(Bt)):(yn.expandByPoint(da.min),yn.expandByPoint(da.max))}yn.getCenter(i);let r=0;for(let s=0,a=e.count;s<a;s++)Bt.fromBufferAttribute(e,s),r=Math.max(r,i.distanceToSquared(Bt));if(n)for(let s=0,a=n.length;s<a;s++){const o=n[s],l=this.morphTargetsRelative;for(let c=0,h=o.count;c<h;c++)Bt.fromBufferAttribute(o,c),l&&(cs.fromBufferAttribute(e,c),Bt.add(cs)),r=Math.max(r,i.distanceToSquared(Bt))}this.boundingSphere.radius=Math.sqrt(r),isNaN(this.boundingSphere.radius)&&lt('BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const e=this.index,n=this.attributes;if(e===null||n.position===void 0||n.normal===void 0||n.uv===void 0){lt("BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const i=n.position,r=n.normal,s=n.uv;let a=this.getAttribute("tangent");(a===void 0||a.count!==i.count)&&(a=new bn(new Float32Array(4*i.count),4),this.setAttribute("tangent",a));const o=[],l=[];for(let _=0;_<i.count;_++)o[_]=new z,l[_]=new z;const c=new z,h=new z,f=new z,u=new at,p=new at,g=new at,S=new z,v=new z;function d(_,R,L){c.fromBufferAttribute(i,_),h.fromBufferAttribute(i,R),f.fromBufferAttribute(i,L),u.fromBufferAttribute(s,_),p.fromBufferAttribute(s,R),g.fromBufferAttribute(s,L),h.sub(c),f.sub(c),p.sub(u),g.sub(u);const T=1/(p.x*g.y-g.x*p.y);isFinite(T)&&(S.copy(h).multiplyScalar(g.y).addScaledVector(f,-p.y).multiplyScalar(T),v.copy(f).multiplyScalar(p.x).addScaledVector(h,-g.x).multiplyScalar(T),o[_].add(S),o[R].add(S),o[L].add(S),l[_].add(v),l[R].add(v),l[L].add(v))}let x=this.groups;x.length===0&&(x=[{start:0,count:e.count}]);for(let _=0,R=x.length;_<R;++_){const L=x[_],T=L.start,D=L.count;for(let V=T,G=T+D;V<G;V+=3)d(e.getX(V+0),e.getX(V+1),e.getX(V+2))}const y=new z,M=new z,E=new z,b=new z;function C(_){E.fromBufferAttribute(r,_),b.copy(E);const R=o[_];y.copy(R),y.sub(E.multiplyScalar(E.dot(R))).normalize(),M.crossVectors(b,R);const T=M.dot(l[_])<0?-1:1;a.setXYZW(_,y.x,y.y,y.z,T)}for(let _=0,R=x.length;_<R;++_){const L=x[_],T=L.start,D=L.count;for(let V=T,G=T+D;V<G;V+=3)C(e.getX(V+0)),C(e.getX(V+1)),C(e.getX(V+2))}this._transformed=!0}computeVertexNormals(){const e=this.index,n=this.getAttribute("position");if(n!==void 0){let i=this.getAttribute("normal");if(i===void 0||i.count!==n.count)i=new bn(new Float32Array(n.count*3),3),this.setAttribute("normal",i);else for(let u=0,p=i.count;u<p;u++)i.setXYZ(u,0,0,0);const r=new z,s=new z,a=new z,o=new z,l=new z,c=new z,h=new z,f=new z;if(e)for(let u=0,p=e.count;u<p;u+=3){const g=e.getX(u+0),S=e.getX(u+1),v=e.getX(u+2);r.fromBufferAttribute(n,g),s.fromBufferAttribute(n,S),a.fromBufferAttribute(n,v),h.subVectors(a,s),f.subVectors(r,s),h.cross(f),o.fromBufferAttribute(i,g),l.fromBufferAttribute(i,S),c.fromBufferAttribute(i,v),o.add(h),l.add(h),c.add(h),i.setXYZ(g,o.x,o.y,o.z),i.setXYZ(S,l.x,l.y,l.z),i.setXYZ(v,c.x,c.y,c.z)}else for(let u=0,p=n.count;u<p;u+=3)r.fromBufferAttribute(n,u+0),s.fromBufferAttribute(n,u+1),a.fromBufferAttribute(n,u+2),h.subVectors(a,s),f.subVectors(r,s),h.cross(f),i.setXYZ(u+0,h.x,h.y,h.z),i.setXYZ(u+1,h.x,h.y,h.z),i.setXYZ(u+2,h.x,h.y,h.z);this.normalizeNormals(),i.needsUpdate=!0}}normalizeNormals(){const e=this.attributes.normal;for(let n=0,i=e.count;n<i;n++)Bt.fromBufferAttribute(e,n),Bt.normalize(),e.setXYZ(n,Bt.x,Bt.y,Bt.z)}toNonIndexed(){function e(o,l){const c=o.array,h=o.itemSize,f=o.normalized,u=new c.constructor(l.length*h);let p=0,g=0;for(let S=0,v=l.length;S<v;S++){o.isInterleavedBufferAttribute?p=l[S]*o.data.stride+o.offset:p=l[S]*h;for(let d=0;d<h;d++)u[g++]=c[p++]}return new bn(u,h,f)}if(this.index===null)return We("BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const n=new ln,i=this.index.array,r=this.attributes;for(const o in r){const l=r[o],c=e(l,i);n.setAttribute(o,c)}const s=this.morphAttributes;for(const o in s){const l=[],c=s[o];for(let h=0,f=c.length;h<f;h++){const u=c[h],p=e(u,i);l.push(p)}n.morphAttributes[o]=l}n.morphTargetsRelative=this.morphTargetsRelative;const a=this.groups;for(let o=0,l=a.length;o<l;o++){const c=a[o];n.addGroup(c.start,c.count,c.materialIndex)}return n}toJSON(){const e={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.parameters!==void 0&&this._transformed===!0?"BufferGeometry":this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0&&this._transformed!==!0){const l=this.parameters;for(const c in l)l[c]!==void 0&&(e[c]=l[c]);return e}e.data={attributes:{}};const n=this.index;n!==null&&(e.data.index={type:n.array.constructor.name,array:Array.prototype.slice.call(n.array)});const i=this.attributes;for(const l in i){const c=i[l];e.data.attributes[l]=c.toJSON(e.data)}const r={};let s=!1;for(const l in this.morphAttributes){const c=this.morphAttributes[l],h=[];for(let f=0,u=c.length;f<u;f++){const p=c[f];h.push(p.toJSON(e.data))}h.length>0&&(r[l]=h,s=!0)}s&&(e.data.morphAttributes=r,e.data.morphTargetsRelative=this.morphTargetsRelative);const a=this.groups;a.length>0&&(e.data.groups=JSON.parse(JSON.stringify(a)));const o=this.boundingSphere;return o!==null&&(e.data.boundingSphere=o.toJSON()),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const n={};this.name=e.name;const i=e.index;i!==null&&this.setIndex(i.clone());const r=e.attributes;for(const c in r){const h=r[c];this.setAttribute(c,h.clone(n))}const s=e.morphAttributes;for(const c in s){const h=[],f=s[c];for(let u=0,p=f.length;u<p;u++)h.push(f[u].clone(n));this.morphAttributes[c]=h}this.morphTargetsRelative=e.morphTargetsRelative;const a=e.groups;for(let c=0,h=a.length;c<h;c++){const f=a[c];this.addGroup(f.start,f.count,f.materialIndex)}const o=e.boundingBox;o!==null&&(this.boundingBox=o.clone());const l=e.boundingSphere;return l!==null&&(this.boundingSphere=l.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this._transformed=e._transformed,this}dispose(){this.dispatchEvent({type:"dispose"})}}let f1=0;class lo extends Yr{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:f1++}),this.uuid=Zs(),this.name="",this.type="Material",this.blending=Ds,this.side=gr,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=yd,this.blendDst=Sd,this.blendEquation=Rr,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new Je(0,0,0),this.blendAlpha=0,this.depthFunc=Gs,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=nm,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Jr,this.stencilZFail=Jr,this.stencilZPass=Jr,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(const n in e){const i=e[n];if(i===void 0){We(`Material: parameter '${n}' has value of undefined.`);continue}const r=this[n];if(r===void 0){We(`Material: '${n}' is not a property of THREE.${this.type}.`);continue}r&&r.isColor?r.set(i):r&&r.isVector2&&i&&i.isVector2||r&&r.isEuler&&i&&i.isEuler||r&&r.isVector3&&i&&i.isVector3?r.copy(i):this[n]=i}}toJSON(e){const n=e===void 0||typeof e=="string";n&&(e={textures:{},images:{}});const i={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};i.uuid=this.uuid,i.type=this.type,this.name!==""&&(i.name=this.name),this.color&&this.color.isColor&&(i.color=this.color.getHex()),this.roughness!==void 0&&(i.roughness=this.roughness),this.metalness!==void 0&&(i.metalness=this.metalness),this.sheen!==void 0&&(i.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(i.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(i.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(i.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(i.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(i.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(i.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(i.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(i.shininess=this.shininess),this.clearcoat!==void 0&&(i.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(i.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(i.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(i.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(i.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,i.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(i.sheenColorMap=this.sheenColorMap.toJSON(e).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(i.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(e).uuid),this.dispersion!==void 0&&(i.dispersion=this.dispersion),this.iridescence!==void 0&&(i.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(i.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(i.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(i.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(i.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(i.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(i.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(i.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(i.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(i.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(i.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(i.lightMap=this.lightMap.toJSON(e).uuid,i.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(i.aoMap=this.aoMap.toJSON(e).uuid,i.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(i.bumpMap=this.bumpMap.toJSON(e).uuid,i.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(i.normalMap=this.normalMap.toJSON(e).uuid,i.normalMapType=this.normalMapType,i.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(i.displacementMap=this.displacementMap.toJSON(e).uuid,i.displacementScale=this.displacementScale,i.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(i.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(i.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(i.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(i.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(i.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(i.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(i.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(i.combine=this.combine)),this.envMapRotation!==void 0&&(i.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(i.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(i.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(i.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(i.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(i.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(i.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(i.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(i.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(i.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(i.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(i.size=this.size),this.shadowSide!==null&&(i.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(i.sizeAttenuation=this.sizeAttenuation),this.blending!==Ds&&(i.blending=this.blending),this.side!==gr&&(i.side=this.side),this.vertexColors===!0&&(i.vertexColors=!0),this.opacity<1&&(i.opacity=this.opacity),this.transparent===!0&&(i.transparent=!0),this.blendSrc!==yd&&(i.blendSrc=this.blendSrc),this.blendDst!==Sd&&(i.blendDst=this.blendDst),this.blendEquation!==Rr&&(i.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(i.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(i.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(i.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(i.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(i.blendAlpha=this.blendAlpha),this.depthFunc!==Gs&&(i.depthFunc=this.depthFunc),this.depthTest===!1&&(i.depthTest=this.depthTest),this.depthWrite===!1&&(i.depthWrite=this.depthWrite),this.colorWrite===!1&&(i.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(i.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==nm&&(i.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(i.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(i.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==Jr&&(i.stencilFail=this.stencilFail),this.stencilZFail!==Jr&&(i.stencilZFail=this.stencilZFail),this.stencilZPass!==Jr&&(i.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(i.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(i.rotation=this.rotation),this.polygonOffset===!0&&(i.polygonOffset=!0),this.polygonOffsetFactor!==0&&(i.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(i.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(i.linewidth=this.linewidth),this.dashSize!==void 0&&(i.dashSize=this.dashSize),this.gapSize!==void 0&&(i.gapSize=this.gapSize),this.scale!==void 0&&(i.scale=this.scale),this.dithering===!0&&(i.dithering=!0),this.alphaTest>0&&(i.alphaTest=this.alphaTest),this.alphaHash===!0&&(i.alphaHash=!0),this.alphaToCoverage===!0&&(i.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(i.premultipliedAlpha=!0),this.forceSinglePass===!0&&(i.forceSinglePass=!0),this.allowOverride===!1&&(i.allowOverride=!1),this.wireframe===!0&&(i.wireframe=!0),this.wireframeLinewidth>1&&(i.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(i.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(i.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(i.flatShading=!0),this.visible===!1&&(i.visible=!1),this.toneMapped===!1&&(i.toneMapped=!1),this.fog===!1&&(i.fog=!1),Object.keys(this.userData).length>0&&(i.userData=this.userData);function r(s){const a=[];for(const o in s){const l=s[o];delete l.metadata,a.push(l)}return a}if(n){const s=r(e.textures),a=r(e.images);s.length>0&&(i.textures=s),a.length>0&&(i.images=a)}return i}fromJSON(e,n){if(e.uuid!==void 0&&(this.uuid=e.uuid),e.name!==void 0&&(this.name=e.name),e.color!==void 0&&this.color!==void 0&&this.color.setHex(e.color),e.roughness!==void 0&&(this.roughness=e.roughness),e.metalness!==void 0&&(this.metalness=e.metalness),e.sheen!==void 0&&(this.sheen=e.sheen),e.sheenColor!==void 0&&(this.sheenColor=new Je().setHex(e.sheenColor)),e.sheenRoughness!==void 0&&(this.sheenRoughness=e.sheenRoughness),e.emissive!==void 0&&this.emissive!==void 0&&this.emissive.setHex(e.emissive),e.specular!==void 0&&this.specular!==void 0&&this.specular.setHex(e.specular),e.specularIntensity!==void 0&&(this.specularIntensity=e.specularIntensity),e.specularColor!==void 0&&this.specularColor!==void 0&&this.specularColor.setHex(e.specularColor),e.shininess!==void 0&&(this.shininess=e.shininess),e.clearcoat!==void 0&&(this.clearcoat=e.clearcoat),e.clearcoatRoughness!==void 0&&(this.clearcoatRoughness=e.clearcoatRoughness),e.dispersion!==void 0&&(this.dispersion=e.dispersion),e.iridescence!==void 0&&(this.iridescence=e.iridescence),e.iridescenceIOR!==void 0&&(this.iridescenceIOR=e.iridescenceIOR),e.iridescenceThicknessRange!==void 0&&(this.iridescenceThicknessRange=e.iridescenceThicknessRange),e.transmission!==void 0&&(this.transmission=e.transmission),e.thickness!==void 0&&(this.thickness=e.thickness),e.attenuationDistance!==void 0&&(this.attenuationDistance=e.attenuationDistance),e.attenuationColor!==void 0&&this.attenuationColor!==void 0&&this.attenuationColor.setHex(e.attenuationColor),e.anisotropy!==void 0&&(this.anisotropy=e.anisotropy),e.anisotropyRotation!==void 0&&(this.anisotropyRotation=e.anisotropyRotation),e.fog!==void 0&&(this.fog=e.fog),e.flatShading!==void 0&&(this.flatShading=e.flatShading),e.blending!==void 0&&(this.blending=e.blending),e.combine!==void 0&&(this.combine=e.combine),e.side!==void 0&&(this.side=e.side),e.shadowSide!==void 0&&(this.shadowSide=e.shadowSide),e.opacity!==void 0&&(this.opacity=e.opacity),e.transparent!==void 0&&(this.transparent=e.transparent),e.alphaTest!==void 0&&(this.alphaTest=e.alphaTest),e.alphaHash!==void 0&&(this.alphaHash=e.alphaHash),e.depthFunc!==void 0&&(this.depthFunc=e.depthFunc),e.depthTest!==void 0&&(this.depthTest=e.depthTest),e.depthWrite!==void 0&&(this.depthWrite=e.depthWrite),e.colorWrite!==void 0&&(this.colorWrite=e.colorWrite),e.blendSrc!==void 0&&(this.blendSrc=e.blendSrc),e.blendDst!==void 0&&(this.blendDst=e.blendDst),e.blendEquation!==void 0&&(this.blendEquation=e.blendEquation),e.blendSrcAlpha!==void 0&&(this.blendSrcAlpha=e.blendSrcAlpha),e.blendDstAlpha!==void 0&&(this.blendDstAlpha=e.blendDstAlpha),e.blendEquationAlpha!==void 0&&(this.blendEquationAlpha=e.blendEquationAlpha),e.blendColor!==void 0&&this.blendColor!==void 0&&this.blendColor.setHex(e.blendColor),e.blendAlpha!==void 0&&(this.blendAlpha=e.blendAlpha),e.stencilWriteMask!==void 0&&(this.stencilWriteMask=e.stencilWriteMask),e.stencilFunc!==void 0&&(this.stencilFunc=e.stencilFunc),e.stencilRef!==void 0&&(this.stencilRef=e.stencilRef),e.stencilFuncMask!==void 0&&(this.stencilFuncMask=e.stencilFuncMask),e.stencilFail!==void 0&&(this.stencilFail=e.stencilFail),e.stencilZFail!==void 0&&(this.stencilZFail=e.stencilZFail),e.stencilZPass!==void 0&&(this.stencilZPass=e.stencilZPass),e.stencilWrite!==void 0&&(this.stencilWrite=e.stencilWrite),e.wireframe!==void 0&&(this.wireframe=e.wireframe),e.wireframeLinewidth!==void 0&&(this.wireframeLinewidth=e.wireframeLinewidth),e.wireframeLinecap!==void 0&&(this.wireframeLinecap=e.wireframeLinecap),e.wireframeLinejoin!==void 0&&(this.wireframeLinejoin=e.wireframeLinejoin),e.rotation!==void 0&&(this.rotation=e.rotation),e.linewidth!==void 0&&(this.linewidth=e.linewidth),e.dashSize!==void 0&&(this.dashSize=e.dashSize),e.gapSize!==void 0&&(this.gapSize=e.gapSize),e.scale!==void 0&&(this.scale=e.scale),e.polygonOffset!==void 0&&(this.polygonOffset=e.polygonOffset),e.polygonOffsetFactor!==void 0&&(this.polygonOffsetFactor=e.polygonOffsetFactor),e.polygonOffsetUnits!==void 0&&(this.polygonOffsetUnits=e.polygonOffsetUnits),e.dithering!==void 0&&(this.dithering=e.dithering),e.alphaToCoverage!==void 0&&(this.alphaToCoverage=e.alphaToCoverage),e.premultipliedAlpha!==void 0&&(this.premultipliedAlpha=e.premultipliedAlpha),e.forceSinglePass!==void 0&&(this.forceSinglePass=e.forceSinglePass),e.allowOverride!==void 0&&(this.allowOverride=e.allowOverride),e.visible!==void 0&&(this.visible=e.visible),e.toneMapped!==void 0&&(this.toneMapped=e.toneMapped),e.userData!==void 0&&(this.userData=e.userData),e.vertexColors!==void 0&&(typeof e.vertexColors=="number"?this.vertexColors=e.vertexColors>0:this.vertexColors=e.vertexColors),e.size!==void 0&&(this.size=e.size),e.sizeAttenuation!==void 0&&(this.sizeAttenuation=e.sizeAttenuation),e.map!==void 0&&(this.map=n[e.map]||null),e.matcap!==void 0&&(this.matcap=n[e.matcap]||null),e.alphaMap!==void 0&&(this.alphaMap=n[e.alphaMap]||null),e.bumpMap!==void 0&&(this.bumpMap=n[e.bumpMap]||null),e.bumpScale!==void 0&&(this.bumpScale=e.bumpScale),e.normalMap!==void 0&&(this.normalMap=n[e.normalMap]||null),e.normalMapType!==void 0&&(this.normalMapType=e.normalMapType),e.normalScale!==void 0){let i=e.normalScale;Array.isArray(i)===!1&&(i=[i,i]),this.normalScale=new at().fromArray(i)}return e.displacementMap!==void 0&&(this.displacementMap=n[e.displacementMap]||null),e.displacementScale!==void 0&&(this.displacementScale=e.displacementScale),e.displacementBias!==void 0&&(this.displacementBias=e.displacementBias),e.roughnessMap!==void 0&&(this.roughnessMap=n[e.roughnessMap]||null),e.metalnessMap!==void 0&&(this.metalnessMap=n[e.metalnessMap]||null),e.emissiveMap!==void 0&&(this.emissiveMap=n[e.emissiveMap]||null),e.emissiveIntensity!==void 0&&(this.emissiveIntensity=e.emissiveIntensity),e.specularMap!==void 0&&(this.specularMap=n[e.specularMap]||null),e.specularIntensityMap!==void 0&&(this.specularIntensityMap=n[e.specularIntensityMap]||null),e.specularColorMap!==void 0&&(this.specularColorMap=n[e.specularColorMap]||null),e.envMap!==void 0&&(this.envMap=n[e.envMap]||null),e.envMapRotation!==void 0&&this.envMapRotation.fromArray(e.envMapRotation),e.envMapIntensity!==void 0&&(this.envMapIntensity=e.envMapIntensity),e.reflectivity!==void 0&&(this.reflectivity=e.reflectivity),e.refractionRatio!==void 0&&(this.refractionRatio=e.refractionRatio),e.lightMap!==void 0&&(this.lightMap=n[e.lightMap]||null),e.lightMapIntensity!==void 0&&(this.lightMapIntensity=e.lightMapIntensity),e.aoMap!==void 0&&(this.aoMap=n[e.aoMap]||null),e.aoMapIntensity!==void 0&&(this.aoMapIntensity=e.aoMapIntensity),e.gradientMap!==void 0&&(this.gradientMap=n[e.gradientMap]||null),e.clearcoatMap!==void 0&&(this.clearcoatMap=n[e.clearcoatMap]||null),e.clearcoatRoughnessMap!==void 0&&(this.clearcoatRoughnessMap=n[e.clearcoatRoughnessMap]||null),e.clearcoatNormalMap!==void 0&&(this.clearcoatNormalMap=n[e.clearcoatNormalMap]||null),e.clearcoatNormalScale!==void 0&&(this.clearcoatNormalScale=new at().fromArray(e.clearcoatNormalScale)),e.iridescenceMap!==void 0&&(this.iridescenceMap=n[e.iridescenceMap]||null),e.iridescenceThicknessMap!==void 0&&(this.iridescenceThicknessMap=n[e.iridescenceThicknessMap]||null),e.transmissionMap!==void 0&&(this.transmissionMap=n[e.transmissionMap]||null),e.thicknessMap!==void 0&&(this.thicknessMap=n[e.thicknessMap]||null),e.anisotropyMap!==void 0&&(this.anisotropyMap=n[e.anisotropyMap]||null),e.sheenColorMap!==void 0&&(this.sheenColorMap=n[e.sheenColorMap]||null),e.sheenRoughnessMap!==void 0&&(this.sheenRoughnessMap=n[e.sheenRoughnessMap]||null),this}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;const n=e.clippingPlanes;let i=null;if(n!==null){const r=n.length;i=new Array(r);for(let s=0;s!==r;++s)i[s]=n[s].clone()}return this.clippingPlanes=i,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.allowOverride=e.allowOverride,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}}const bi=new z,mu=new z,Bo=new z,Yi=new z,gu=new z,zo=new z,xu=new z;class Xx{constructor(e=new z,n=new z(0,0,-1)){this.origin=e,this.direction=n}set(e,n){return this.origin.copy(e),this.direction.copy(n),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,n){return n.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,bi)),this}closestPointToPoint(e,n){n.subVectors(e,this.origin);const i=n.dot(this.direction);return i<0?n.copy(this.origin):n.copy(this.origin).addScaledVector(this.direction,i)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){const n=bi.subVectors(e,this.origin).dot(this.direction);return n<0?this.origin.distanceToSquared(e):(bi.copy(this.origin).addScaledVector(this.direction,n),bi.distanceToSquared(e))}distanceSqToSegment(e,n,i,r){mu.copy(e).add(n).multiplyScalar(.5),Bo.copy(n).sub(e).normalize(),Yi.copy(this.origin).sub(mu);const s=e.distanceTo(n)*.5,a=-this.direction.dot(Bo),o=Yi.dot(this.direction),l=-Yi.dot(Bo),c=Yi.lengthSq(),h=Math.abs(1-a*a);let f,u,p,g;if(h>0)if(f=a*l-o,u=a*o-l,g=s*h,f>=0)if(u>=-g)if(u<=g){const S=1/h;f*=S,u*=S,p=f*(f+a*u+2*o)+u*(a*f+u+2*l)+c}else u=s,f=Math.max(0,-(a*u+o)),p=-f*f+u*(u+2*l)+c;else u=-s,f=Math.max(0,-(a*u+o)),p=-f*f+u*(u+2*l)+c;else u<=-g?(f=Math.max(0,-(-a*s+o)),u=f>0?-s:Math.min(Math.max(-s,-l),s),p=-f*f+u*(u+2*l)+c):u<=g?(f=0,u=Math.min(Math.max(-s,-l),s),p=u*(u+2*l)+c):(f=Math.max(0,-(a*s+o)),u=f>0?s:Math.min(Math.max(-s,-l),s),p=-f*f+u*(u+2*l)+c);else u=a>0?-s:s,f=Math.max(0,-(a*u+o)),p=-f*f+u*(u+2*l)+c;return i&&i.copy(this.origin).addScaledVector(this.direction,f),r&&r.copy(mu).addScaledVector(Bo,u),p}intersectSphere(e,n){bi.subVectors(e.center,this.origin);const i=bi.dot(this.direction),r=bi.dot(bi)-i*i,s=e.radius*e.radius;if(r>s)return null;const a=Math.sqrt(s-r),o=i-a,l=i+a;return l<0?null:o<0?this.at(l,n):this.at(o,n)}intersectsSphere(e){return e.radius<0?!1:this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){const n=e.normal.dot(this.direction);if(n===0)return e.distanceToPoint(this.origin)===0?0:null;const i=-(this.origin.dot(e.normal)+e.constant)/n;return i>=0?i:null}intersectPlane(e,n){const i=this.distanceToPlane(e);return i===null?null:this.at(i,n)}intersectsPlane(e){const n=e.distanceToPoint(this.origin);return n===0||e.normal.dot(this.direction)*n<0}intersectBox(e,n){let i,r,s,a,o,l;const c=1/this.direction.x,h=1/this.direction.y,f=1/this.direction.z,u=this.origin;return c>=0?(i=(e.min.x-u.x)*c,r=(e.max.x-u.x)*c):(i=(e.max.x-u.x)*c,r=(e.min.x-u.x)*c),h>=0?(s=(e.min.y-u.y)*h,a=(e.max.y-u.y)*h):(s=(e.max.y-u.y)*h,a=(e.min.y-u.y)*h),i>a||s>r||((s>i||isNaN(i))&&(i=s),(a<r||isNaN(r))&&(r=a),f>=0?(o=(e.min.z-u.z)*f,l=(e.max.z-u.z)*f):(o=(e.max.z-u.z)*f,l=(e.min.z-u.z)*f),i>l||o>r)||((o>i||i!==i)&&(i=o),(l<r||r!==r)&&(r=l),r<0)?null:this.at(i>=0?i:r,n)}intersectsBox(e){return this.intersectBox(e,bi)!==null}intersectTriangle(e,n,i,r,s){gu.subVectors(n,e),zo.subVectors(i,e),xu.crossVectors(gu,zo);let a=this.direction.dot(xu),o;if(a>0){if(r)return null;o=1}else if(a<0)o=-1,a=-a;else return null;Yi.subVectors(this.origin,e);const l=o*this.direction.dot(zo.crossVectors(Yi,zo));if(l<0)return null;const c=o*this.direction.dot(gu.cross(Yi));if(c<0||l+c>a)return null;const h=-o*Yi.dot(xu);return h<0?null:this.at(h/a,s)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class Da extends lo{constructor(e){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new Je(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new jr,this.combine=Ex,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}}const _m=new Pt,wr=new Xx,Vo=new gc,ym=new z,Ho=new z,Go=new z,Wo=new z,vu=new z,jo=new z,Sm=new z,Xo=new z;class zn extends xn{constructor(e=new ln,n=new Da){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=n,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(e,n){return super.copy(e,n),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){const n=this.geometry.morphAttributes,i=Object.keys(n);if(i.length>0){const r=n[i[0]];if(r!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,a=r.length;s<a;s++){const o=r[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=s}}}}getVertexPosition(e,n){const i=this.geometry,r=i.attributes.position,s=i.morphAttributes.position,a=i.morphTargetsRelative;n.fromBufferAttribute(r,e);const o=this.morphTargetInfluences;if(s&&o){jo.set(0,0,0);for(let l=0,c=s.length;l<c;l++){const h=o[l],f=s[l];h!==0&&(vu.fromBufferAttribute(f,e),a?jo.addScaledVector(vu,h):jo.addScaledVector(vu.sub(n),h))}n.add(jo)}return n}raycast(e,n){const i=this.geometry,r=this.material,s=this.matrixWorld;r!==void 0&&(i.boundingSphere===null&&i.computeBoundingSphere(),Vo.copy(i.boundingSphere),Vo.applyMatrix4(s),wr.copy(e.ray).recast(e.near),!(Vo.containsPoint(wr.origin)===!1&&(wr.intersectSphere(Vo,ym)===null||wr.origin.distanceToSquared(ym)>(e.far-e.near)**2))&&(_m.copy(s).invert(),wr.copy(e.ray).applyMatrix4(_m),!(i.boundingBox!==null&&wr.intersectsBox(i.boundingBox)===!1)&&this._computeIntersections(e,n,wr)))}_computeIntersections(e,n,i){let r;const s=this.geometry,a=this.material,o=s.index,l=s.attributes.position,c=s.attributes.uv,h=s.attributes.uv1,f=s.attributes.normal,u=s.groups,p=s.drawRange;if(o!==null)if(Array.isArray(a))for(let g=0,S=u.length;g<S;g++){const v=u[g],d=a[v.materialIndex],x=Math.max(v.start,p.start),y=Math.min(o.count,Math.min(v.start+v.count,p.start+p.count));for(let M=x,E=y;M<E;M+=3){const b=o.getX(M),C=o.getX(M+1),_=o.getX(M+2);r=$o(this,d,e,i,c,h,f,b,C,_),r&&(r.faceIndex=Math.floor(M/3),r.face.materialIndex=v.materialIndex,n.push(r))}}else{const g=Math.max(0,p.start),S=Math.min(o.count,p.start+p.count);for(let v=g,d=S;v<d;v+=3){const x=o.getX(v),y=o.getX(v+1),M=o.getX(v+2);r=$o(this,a,e,i,c,h,f,x,y,M),r&&(r.faceIndex=Math.floor(v/3),n.push(r))}}else if(l!==void 0)if(Array.isArray(a))for(let g=0,S=u.length;g<S;g++){const v=u[g],d=a[v.materialIndex],x=Math.max(v.start,p.start),y=Math.min(l.count,Math.min(v.start+v.count,p.start+p.count));for(let M=x,E=y;M<E;M+=3){const b=M,C=M+1,_=M+2;r=$o(this,d,e,i,c,h,f,b,C,_),r&&(r.faceIndex=Math.floor(M/3),r.face.materialIndex=v.materialIndex,n.push(r))}}else{const g=Math.max(0,p.start),S=Math.min(l.count,p.start+p.count);for(let v=g,d=S;v<d;v+=3){const x=v,y=v+1,M=v+2;r=$o(this,a,e,i,c,h,f,x,y,M),r&&(r.faceIndex=Math.floor(v/3),n.push(r))}}}}function h1(t,e,n,i,r,s,a,o){let l;if(e.side===gn?l=i.intersectTriangle(a,s,r,!0,o):l=i.intersectTriangle(r,s,a,e.side===gr,o),l===null)return null;Xo.copy(o),Xo.applyMatrix4(t.matrixWorld);const c=n.ray.origin.distanceTo(Xo);return c<n.near||c>n.far?null:{distance:c,point:Xo.clone(),object:t}}function $o(t,e,n,i,r,s,a,o,l,c){t.getVertexPosition(o,Ho),t.getVertexPosition(l,Go),t.getVertexPosition(c,Wo);const h=h1(t,e,n,i,Ho,Go,Wo,Sm);if(h){const f=new z;Kn.getBarycoord(Sm,Ho,Go,Wo,f),r&&(h.uv=Kn.getInterpolatedAttribute(r,o,l,c,f,new at)),s&&(h.uv1=Kn.getInterpolatedAttribute(s,o,l,c,f,new at)),a&&(h.normal=Kn.getInterpolatedAttribute(a,o,l,c,f,new z),h.normal.dot(i.direction)>0&&h.normal.multiplyScalar(-1));const u={a:o,b:l,c,normal:new z,materialIndex:0};Kn.getNormal(Ho,Go,Wo,u.normal),h.face=u,h.barycoord=f}return h}class p1 extends on{constructor(e=null,n=1,i=1,r,s,a,o,l,c=Wt,h=Wt,f,u){super(null,a,o,l,c,h,r,s,f,u),this.isDataTexture=!0,this.image={data:e,width:n,height:i},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}const _u=new z,m1=new z,g1=new $e;class Ar{constructor(e=new z(1,0,0),n=0){this.isPlane=!0,this.normal=e,this.constant=n}set(e,n){return this.normal.copy(e),this.constant=n,this}setComponents(e,n,i,r){return this.normal.set(e,n,i),this.constant=r,this}setFromNormalAndCoplanarPoint(e,n){return this.normal.copy(e),this.constant=-n.dot(this.normal),this}setFromCoplanarPoints(e,n,i){const r=_u.subVectors(i,n).cross(m1.subVectors(e,n)).normalize();return this.setFromNormalAndCoplanarPoint(r,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){const e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,n){return n.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,n,i=!0){const r=e.delta(_u),s=this.normal.dot(r);if(s===0)return this.distanceToPoint(e.start)===0?n.copy(e.start):null;const a=-(e.start.dot(this.normal)+this.constant)/s;return i===!0&&(a<0||a>1)?null:n.copy(e.start).addScaledVector(r,a)}intersectsLine(e){const n=this.distanceToPoint(e.start),i=this.distanceToPoint(e.end);return n<0&&i>0||i<0&&n>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,n){const i=n||g1.getNormalMatrix(e),r=this.coplanarPoint(_u).applyMatrix4(e),s=this.normal.applyMatrix3(i).normalize();return this.constant=-r.dot(s),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}}const Er=new gc,x1=new at(.5,.5),qo=new z;class $x{constructor(e=new Ar,n=new Ar,i=new Ar,r=new Ar,s=new Ar,a=new Ar){this.planes=[e,n,i,r,s,a]}set(e,n,i,r,s,a){const o=this.planes;return o[0].copy(e),o[1].copy(n),o[2].copy(i),o[3].copy(r),o[4].copy(s),o[5].copy(a),this}copy(e){const n=this.planes;for(let i=0;i<6;i++)n[i].copy(e.planes[i]);return this}setFromProjectionMatrix(e,n=hi,i=!1){const r=this.planes,s=e.elements,a=s[0],o=s[1],l=s[2],c=s[3],h=s[4],f=s[5],u=s[6],p=s[7],g=s[8],S=s[9],v=s[10],d=s[11],x=s[12],y=s[13],M=s[14],E=s[15];if(r[0].setComponents(c-a,p-h,d-g,E-x).normalize(),r[1].setComponents(c+a,p+h,d+g,E+x).normalize(),r[2].setComponents(c+o,p+f,d+S,E+y).normalize(),r[3].setComponents(c-o,p-f,d-S,E-y).normalize(),i)r[4].setComponents(l,u,v,M).normalize(),r[5].setComponents(c-l,p-u,d-v,E-M).normalize();else if(r[4].setComponents(c-l,p-u,d-v,E-M).normalize(),n===hi)r[5].setComponents(c+l,p+u,d+v,E+M).normalize();else if(n===Yl)r[5].setComponents(l,u,v,M).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+n);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),Er.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{const n=e.geometry;n.boundingSphere===null&&n.computeBoundingSphere(),Er.copy(n.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(Er)}intersectsSprite(e){Er.center.set(0,0,0);const n=x1.distanceTo(e.center);return Er.radius=.7071067811865476+n,Er.applyMatrix4(e.matrixWorld),this.intersectsSphere(Er)}intersectsSphere(e){const n=this.planes,i=e.center,r=-e.radius;for(let s=0;s<6;s++)if(n[s].distanceToPoint(i)<r)return!1;return!0}intersectsBox(e){const n=this.planes;for(let i=0;i<6;i++){const r=n[i];if(qo.x=r.normal.x>0?e.max.x:e.min.x,qo.y=r.normal.y>0?e.max.y:e.min.y,qo.z=r.normal.z>0?e.max.z:e.min.z,r.distanceToPoint(qo)<0)return!1}return!0}containsPoint(e){const n=this.planes;for(let i=0;i<6;i++)if(n[i].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}class lf extends lo{constructor(e){super(),this.isPointsMaterial=!0,this.type="PointsMaterial",this.color=new Je(16777215),this.map=null,this.alphaMap=null,this.size=1,this.sizeAttenuation=!0,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.alphaMap=e.alphaMap,this.size=e.size,this.sizeAttenuation=e.sizeAttenuation,this.fog=e.fog,this}}const Mm=new Pt,cf=new Xx,Yo=new gc,Ko=new z;class wm extends xn{constructor(e=new ln,n=new lf){super(),this.isPoints=!0,this.type="Points",this.geometry=e,this.material=n,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(e,n){return super.copy(e,n),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}raycast(e,n){const i=this.geometry,r=this.matrixWorld,s=e.params.Points.threshold,a=i.drawRange;if(i.boundingSphere===null&&i.computeBoundingSphere(),Yo.copy(i.boundingSphere),Yo.applyMatrix4(r),Yo.radius+=s,e.ray.intersectsSphere(Yo)===!1)return;Mm.copy(r).invert(),cf.copy(e.ray).applyMatrix4(Mm);const o=s/((this.scale.x+this.scale.y+this.scale.z)/3),l=o*o,c=i.index,f=i.attributes.position;if(c!==null){const u=Math.max(0,a.start),p=Math.min(c.count,a.start+a.count);for(let g=u,S=p;g<S;g++){const v=c.getX(g);Ko.fromBufferAttribute(f,v),Em(Ko,v,l,r,e,n,this)}}else{const u=Math.max(0,a.start),p=Math.min(f.count,a.start+a.count);for(let g=u,S=p;g<S;g++)Ko.fromBufferAttribute(f,g),Em(Ko,g,l,r,e,n,this)}}updateMorphTargets(){const n=this.geometry.morphAttributes,i=Object.keys(n);if(i.length>0){const r=n[i[0]];if(r!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,a=r.length;s<a;s++){const o=r[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=s}}}}}function Em(t,e,n,i,r,s,a){const o=cf.distanceSqToPoint(t);if(o<n){const l=new z;cf.closestPointToPoint(t,l),l.applyMatrix4(i);const c=r.ray.origin.distanceTo(l);if(c<r.near||c>r.far)return;s.push({distance:c,distanceToRay:Math.sqrt(o),point:l,index:e,face:null,faceIndex:null,barycoord:null,object:a})}}class qx extends on{constructor(e=[],n=Gr,i,r,s,a,o,l,c,h){super(e,n,i,r,s,a,o,l,c,h),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}}class js extends on{constructor(e,n,i=vi,r,s,a,o=Wt,l=Wt,c,h=Bi,f=1){if(h!==Bi&&h!==Ur)throw new Error("THREE.DepthTexture: format must be either THREE.DepthFormat or THREE.DepthStencilFormat");const u={width:e,height:n,depth:f};super(u,r,s,a,o,l,h,i,c),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.source=new _h(Object.assign({},e.image)),this.compareFunction=e.compareFunction,this}toJSON(e){const n=super.toJSON(e);return this.compareFunction!==null&&(n.compareFunction=this.compareFunction),n}}class v1 extends js{constructor(e,n=vi,i=Gr,r,s,a=Wt,o=Wt,l,c=Bi){const h={width:e,height:e,depth:1},f=[h,h,h,h,h,h];super(e,e,n,i,r,s,a,o,l,c),this.image=f,this.isCubeDepthTexture=!0,this.isCubeTexture=!0}get images(){return this.image}set images(e){this.image=e}}class Yx extends on{constructor(e=null){super(),this.sourceTexture=e,this.isExternalTexture=!0}copy(e){return super.copy(e),this.sourceTexture=e.sourceTexture,this}}class co extends ln{constructor(e=1,n=1,i=1,r=1,s=1,a=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:n,depth:i,widthSegments:r,heightSegments:s,depthSegments:a};const o=this;r=Math.floor(r),s=Math.floor(s),a=Math.floor(a);const l=[],c=[],h=[],f=[];let u=0,p=0;g("z","y","x",-1,-1,i,n,e,a,s,0),g("z","y","x",1,-1,i,n,-e,a,s,1),g("x","z","y",1,1,e,i,n,r,a,2),g("x","z","y",1,-1,e,i,-n,r,a,3),g("x","y","z",1,-1,e,n,i,r,s,4),g("x","y","z",-1,-1,e,n,-i,r,s,5),this.setIndex(l),this.setAttribute("position",new Ht(c,3)),this.setAttribute("normal",new Ht(h,3)),this.setAttribute("uv",new Ht(f,2));function g(S,v,d,x,y,M,E,b,C,_,R){const L=M/C,T=E/_,D=M/2,V=E/2,G=b/2,k=C+1,Z=_+1;let B=0,U=0;const q=new z;for(let ne=0;ne<Z;ne++){const ce=ne*T-V;for(let ue=0;ue<k;ue++){const Le=ue*L-D;q[S]=Le*x,q[v]=ce*y,q[d]=G,c.push(q.x,q.y,q.z),q[S]=0,q[v]=0,q[d]=b>0?1:-1,h.push(q.x,q.y,q.z),f.push(ue/C),f.push(1-ne/_),B+=1}}for(let ne=0;ne<_;ne++)for(let ce=0;ce<C;ce++){const ue=u+ce+k*ne,Le=u+ce+k*(ne+1),Ye=u+(ce+1)+k*(ne+1),Be=u+(ce+1)+k*ne;l.push(ue,Le,Be),l.push(Le,Ye,Be),U+=6}o.addGroup(p,U,R),p+=U,u+=B}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new co(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}}class yh extends ln{constructor(e=[],n=[],i=1,r=0){super(),this.type="PolyhedronGeometry",this.parameters={vertices:e,indices:n,radius:i,detail:r};const s=[],a=[];o(r),c(i),h(),this.setAttribute("position",new Ht(s,3)),this.setAttribute("normal",new Ht(s.slice(),3)),this.setAttribute("uv",new Ht(a,2)),r===0?this.computeVertexNormals():this.normalizeNormals();function o(x){const y=new z,M=new z,E=new z;for(let b=0;b<n.length;b+=3)p(n[b+0],y),p(n[b+1],M),p(n[b+2],E),l(y,M,E,x)}function l(x,y,M,E){const b=E+1,C=[];for(let _=0;_<=b;_++){C[_]=[];const R=x.clone().lerp(M,_/b),L=y.clone().lerp(M,_/b),T=b-_;for(let D=0;D<=T;D++)D===0&&_===b?C[_][D]=R:C[_][D]=R.clone().lerp(L,D/T)}for(let _=0;_<b;_++)for(let R=0;R<2*(b-_)-1;R++){const L=Math.floor(R/2);R%2===0?(u(C[_][L+1]),u(C[_+1][L]),u(C[_][L])):(u(C[_][L+1]),u(C[_+1][L+1]),u(C[_+1][L]))}}function c(x){const y=new z;for(let M=0;M<s.length;M+=3)y.x=s[M+0],y.y=s[M+1],y.z=s[M+2],y.normalize().multiplyScalar(x),s[M+0]=y.x,s[M+1]=y.y,s[M+2]=y.z}function h(){const x=new z;for(let y=0;y<s.length;y+=3){x.x=s[y+0],x.y=s[y+1],x.z=s[y+2];const M=v(x)/2/Math.PI+.5,E=d(x)/Math.PI+.5;a.push(M,1-E)}g(),f()}function f(){for(let x=0;x<a.length;x+=6){const y=a[x+0],M=a[x+2],E=a[x+4],b=Math.max(y,M,E),C=Math.min(y,M,E);b>.9&&C<.1&&(y<.2&&(a[x+0]+=1),M<.2&&(a[x+2]+=1),E<.2&&(a[x+4]+=1))}}function u(x){s.push(x.x,x.y,x.z)}function p(x,y){const M=x*3;y.x=e[M+0],y.y=e[M+1],y.z=e[M+2]}function g(){const x=new z,y=new z,M=new z,E=new z,b=new at,C=new at,_=new at;for(let R=0,L=0;R<s.length;R+=9,L+=6){x.set(s[R+0],s[R+1],s[R+2]),y.set(s[R+3],s[R+4],s[R+5]),M.set(s[R+6],s[R+7],s[R+8]),b.set(a[L+0],a[L+1]),C.set(a[L+2],a[L+3]),_.set(a[L+4],a[L+5]),E.copy(x).add(y).add(M).divideScalar(3);const T=v(E);S(b,L+0,x,T),S(C,L+2,y,T),S(_,L+4,M,T)}}function S(x,y,M,E){E<0&&x.x===1&&(a[y]=x.x-1),M.x===0&&M.z===0&&(a[y]=E/2/Math.PI+.5)}function v(x){return Math.atan2(x.z,-x.x)}function d(x){return Math.atan2(-x.y,Math.sqrt(x.x*x.x+x.z*x.z))}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new yh(e.vertices,e.indices,e.radius,e.detail)}}class Sh extends yh{constructor(e=1,n=0){const i=(1+Math.sqrt(5))/2,r=[-1,i,0,1,i,0,-1,-i,0,1,-i,0,0,-1,i,0,1,i,0,-1,-i,0,1,-i,i,0,-1,i,0,1,-i,0,-1,-i,0,1],s=[0,11,5,0,5,1,0,1,7,0,7,10,0,10,11,1,5,9,5,11,4,11,10,2,10,7,6,7,1,8,3,9,4,3,4,2,3,2,6,3,6,8,3,8,9,4,9,5,2,4,11,6,2,10,8,6,7,9,8,1];super(r,s,e,n),this.type="IcosahedronGeometry",this.parameters={radius:e,detail:n}}static fromJSON(e){return new Sh(e.radius,e.detail)}}class xc extends ln{constructor(e=1,n=1,i=1,r=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:n,widthSegments:i,heightSegments:r};const s=e/2,a=n/2,o=Math.floor(i),l=Math.floor(r),c=o+1,h=l+1,f=e/o,u=n/l,p=[],g=[],S=[],v=[];for(let d=0;d<h;d++){const x=d*u-a;for(let y=0;y<c;y++){const M=y*f-s;g.push(M,-x,0),S.push(0,0,1),v.push(y/o),v.push(1-d/l)}}for(let d=0;d<l;d++)for(let x=0;x<o;x++){const y=x+c*d,M=x+c*(d+1),E=x+1+c*(d+1),b=x+1+c*d;p.push(y,M,b),p.push(M,E,b)}this.setIndex(p),this.setAttribute("position",new Ht(g,3)),this.setAttribute("normal",new Ht(S,3)),this.setAttribute("uv",new Ht(v,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new xc(e.width,e.height,e.widthSegments,e.heightSegments)}}class Mh extends ln{constructor(e=.5,n=1,i=32,r=1,s=0,a=Math.PI*2){super(),this.type="RingGeometry",this.parameters={innerRadius:e,outerRadius:n,thetaSegments:i,phiSegments:r,thetaStart:s,thetaLength:a},i=Math.max(3,i),r=Math.max(1,r);const o=[],l=[],c=[],h=[];let f=e;const u=(n-e)/r,p=new z,g=new at;for(let S=0;S<=r;S++){for(let v=0;v<=i;v++){const d=s+v/i*a;p.x=f*Math.cos(d),p.y=f*Math.sin(d),l.push(p.x,p.y,p.z),c.push(0,0,1),g.x=(p.x/n+1)/2,g.y=(p.y/n+1)/2,h.push(g.x,g.y)}f+=u}for(let S=0;S<r;S++){const v=S*(i+1);for(let d=0;d<i;d++){const x=d+v,y=x,M=x+i+1,E=x+i+2,b=x+1;o.push(y,M,b),o.push(M,E,b)}}this.setIndex(o),this.setAttribute("position",new Ht(l,3)),this.setAttribute("normal",new Ht(c,3)),this.setAttribute("uv",new Ht(h,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Mh(e.innerRadius,e.outerRadius,e.thetaSegments,e.phiSegments,e.thetaStart,e.thetaLength)}}class wh extends ln{constructor(e=1,n=32,i=16,r=0,s=Math.PI*2,a=0,o=Math.PI){super(),this.type="SphereGeometry",this.parameters={radius:e,widthSegments:n,heightSegments:i,phiStart:r,phiLength:s,thetaStart:a,thetaLength:o},n=Math.max(3,Math.floor(n)),i=Math.max(2,Math.floor(i));const l=Math.min(a+o,Math.PI);let c=0;const h=[],f=new z,u=new z,p=[],g=[],S=[],v=[];for(let d=0;d<=i;d++){const x=[],y=d/i,M=a+y*o,E=e*Math.cos(M),b=Math.sqrt(e*e-E*E);let C=0;d===0&&a===0?C=.5/n:d===i&&l===Math.PI&&(C=-.5/n);for(let _=0;_<=n;_++){const R=_/n,L=r+R*s;f.x=-b*Math.cos(L),f.y=E,f.z=b*Math.sin(L),g.push(f.x,f.y,f.z),u.copy(f).normalize(),S.push(u.x,u.y,u.z),v.push(R+C,1-y),x.push(c++)}h.push(x)}for(let d=0;d<i;d++)for(let x=0;x<n;x++){const y=h[d][x+1],M=h[d][x],E=h[d+1][x],b=h[d+1][x+1];(d!==0||a>0)&&p.push(y,M,b),(d!==i-1||l<Math.PI)&&p.push(M,E,b)}this.setIndex(p),this.setAttribute("position",new Ht(g,3)),this.setAttribute("normal",new Ht(S,3)),this.setAttribute("uv",new Ht(v,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new wh(e.radius,e.widthSegments,e.heightSegments,e.phiStart,e.phiLength,e.thetaStart,e.thetaLength)}}function Xs(t){const e={};for(const n in t){e[n]={};for(const i in t[n]){const r=t[n][i];if(bm(r))r.isRenderTargetTexture?(We("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[n][i]=null):e[n][i]=r.clone();else if(Array.isArray(r))if(bm(r[0])){const s=[];for(let a=0,o=r.length;a<o;a++)s[a]=r[a].clone();e[n][i]=s}else e[n][i]=r.slice();else e[n][i]=r}}return e}function rn(t){const e={};for(let n=0;n<t.length;n++){const i=Xs(t[n]);for(const r in i)e[r]=i[r]}return e}function bm(t){return t&&(t.isColor||t.isMatrix3||t.isMatrix4||t.isVector2||t.isVector3||t.isVector4||t.isTexture||t.isQuaternion)}function _1(t){const e=[];for(let n=0;n<t.length;n++)e.push(t[n].clone());return e}function Kx(t){const e=t.getRenderTarget();return e===null?t.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:st.workingColorSpace}const y1={clone:Xs,merge:rn};var S1=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,M1=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class _i extends lo{constructor(e){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=S1,this.fragmentShader=M1,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=Xs(e.uniforms),this.uniformsGroups=_1(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this.defaultAttributeValues=Object.assign({},e.defaultAttributeValues),this.index0AttributeName=e.index0AttributeName,this.uniformsNeedUpdate=e.uniformsNeedUpdate,this}toJSON(e){const n=super.toJSON(e);n.glslVersion=this.glslVersion,n.uniforms={};for(const r in this.uniforms){const a=this.uniforms[r].value;a&&a.isTexture?n.uniforms[r]={type:"t",value:a.toJSON(e).uuid}:a&&a.isColor?n.uniforms[r]={type:"c",value:a.getHex()}:a&&a.isVector2?n.uniforms[r]={type:"v2",value:a.toArray()}:a&&a.isVector3?n.uniforms[r]={type:"v3",value:a.toArray()}:a&&a.isVector4?n.uniforms[r]={type:"v4",value:a.toArray()}:a&&a.isMatrix3?n.uniforms[r]={type:"m3",value:a.toArray()}:a&&a.isMatrix4?n.uniforms[r]={type:"m4",value:a.toArray()}:n.uniforms[r]={value:a}}Object.keys(this.defines).length>0&&(n.defines=this.defines),n.vertexShader=this.vertexShader,n.fragmentShader=this.fragmentShader,n.lights=this.lights,n.clipping=this.clipping;const i={};for(const r in this.extensions)this.extensions[r]===!0&&(i[r]=!0);return Object.keys(i).length>0&&(n.extensions=i),n}fromJSON(e,n){if(super.fromJSON(e,n),e.uniforms!==void 0)for(const i in e.uniforms){const r=e.uniforms[i];switch(this.uniforms[i]={},r.type){case"t":this.uniforms[i].value=n[r.value]||null;break;case"c":this.uniforms[i].value=new Je().setHex(r.value);break;case"v2":this.uniforms[i].value=new at().fromArray(r.value);break;case"v3":this.uniforms[i].value=new z().fromArray(r.value);break;case"v4":this.uniforms[i].value=new At().fromArray(r.value);break;case"m3":this.uniforms[i].value=new $e().fromArray(r.value);break;case"m4":this.uniforms[i].value=new Pt().fromArray(r.value);break;default:this.uniforms[i].value=r.value}}if(e.defines!==void 0&&(this.defines=e.defines),e.vertexShader!==void 0&&(this.vertexShader=e.vertexShader),e.fragmentShader!==void 0&&(this.fragmentShader=e.fragmentShader),e.glslVersion!==void 0&&(this.glslVersion=e.glslVersion),e.extensions!==void 0)for(const i in e.extensions)this.extensions[i]=e.extensions[i];return e.lights!==void 0&&(this.lights=e.lights),e.clipping!==void 0&&(this.clipping=e.clipping),this}}class w1 extends _i{constructor(e){super(e),this.isRawShaderMaterial=!0,this.type="RawShaderMaterial"}}class E1 extends lo{constructor(e){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=SS,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}}class b1 extends lo{constructor(e){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}}const Zo=new z,Qo=new Qs,ai=new z;class Zx extends xn{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new Pt,this.projectionMatrix=new Pt,this.projectionMatrixInverse=new Pt,this.coordinateSystem=hi,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(e,n){return super.copy(e,n),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorld.decompose(Zo,Qo,ai),ai.x===1&&ai.y===1&&ai.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(Zo,Qo,ai.set(1,1,1)).invert()}updateWorldMatrix(e,n,i=!1){super.updateWorldMatrix(e,n,i),this.matrixWorld.decompose(Zo,Qo,ai),ai.x===1&&ai.y===1&&ai.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(Zo,Qo,ai.set(1,1,1)).invert()}clone(){return new this.constructor().copy(this)}}const Ki=new z,Tm=new at,Am=new at;class kn extends Zx{constructor(e=50,n=1,i=.1,r=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=i,this.far=r,this.focus=10,this.aspect=n,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,n){return super.copy(e,n),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){const n=.5*this.getFilmHeight()/e;this.fov=Ja*2*Math.atan(n),this.updateProjectionMatrix()}getFocalLength(){const e=Math.tan(Pa*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return Ja*2*Math.atan(Math.tan(Pa*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,n,i){Ki.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(Ki.x,Ki.y).multiplyScalar(-e/Ki.z),Ki.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),i.set(Ki.x,Ki.y).multiplyScalar(-e/Ki.z)}getViewSize(e,n){return this.getViewBounds(e,Tm,Am),n.subVectors(Am,Tm)}setViewOffset(e,n,i,r,s,a){this.aspect=e/n,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=n,this.view.offsetX=i,this.view.offsetY=r,this.view.width=s,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=this.near;let n=e*Math.tan(Pa*.5*this.fov)/this.zoom,i=2*n,r=this.aspect*i,s=-.5*r;const a=this.view;if(this.view!==null&&this.view.enabled){const l=a.fullWidth,c=a.fullHeight;s+=a.offsetX*r/l,n-=a.offsetY*i/c,r*=a.width/l,i*=a.height/c}const o=this.filmOffset;o!==0&&(s+=e*o/this.getFilmWidth()),this.projectionMatrix.makePerspective(s,s+r,n,n-i,e,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const n=super.toJSON(e);return n.object.fov=this.fov,n.object.zoom=this.zoom,n.object.near=this.near,n.object.far=this.far,n.object.focus=this.focus,n.object.aspect=this.aspect,this.view!==null&&(n.object.view=Object.assign({},this.view)),n.object.filmGauge=this.filmGauge,n.object.filmOffset=this.filmOffset,n}}class Qx extends Zx{constructor(e=-1,n=1,i=1,r=-1,s=.1,a=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=n,this.top=i,this.bottom=r,this.near=s,this.far=a,this.updateProjectionMatrix()}copy(e,n){return super.copy(e,n),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,n,i,r,s,a){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=n,this.view.offsetX=i,this.view.offsetY=r,this.view.width=s,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=(this.right-this.left)/(2*this.zoom),n=(this.top-this.bottom)/(2*this.zoom),i=(this.right+this.left)/2,r=(this.top+this.bottom)/2;let s=i-e,a=i+e,o=r+n,l=r-n;if(this.view!==null&&this.view.enabled){const c=(this.right-this.left)/this.view.fullWidth/this.zoom,h=(this.top-this.bottom)/this.view.fullHeight/this.zoom;s+=c*this.view.offsetX,a=s+c*this.view.width,o-=h*this.view.offsetY,l=o-h*this.view.height}this.projectionMatrix.makeOrthographic(s,a,o,l,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const n=super.toJSON(e);return n.object.zoom=this.zoom,n.object.left=this.left,n.object.right=this.right,n.object.top=this.top,n.object.bottom=this.bottom,n.object.near=this.near,n.object.far=this.far,this.view!==null&&(n.object.view=Object.assign({},this.view)),n}}const us=-90,ds=1;class T1 extends xn{constructor(e,n,i){super(),this.type="CubeCamera",this.renderTarget=i,this.coordinateSystem=null,this.activeMipmapLevel=0;const r=new kn(us,ds,e,n);r.layers=this.layers,this.add(r);const s=new kn(us,ds,e,n);s.layers=this.layers,this.add(s);const a=new kn(us,ds,e,n);a.layers=this.layers,this.add(a);const o=new kn(us,ds,e,n);o.layers=this.layers,this.add(o);const l=new kn(us,ds,e,n);l.layers=this.layers,this.add(l);const c=new kn(us,ds,e,n);c.layers=this.layers,this.add(c)}updateCoordinateSystem(){const e=this.coordinateSystem,n=this.children.concat(),[i,r,s,a,o,l]=n;for(const c of n)this.remove(c);if(e===hi)i.up.set(0,1,0),i.lookAt(1,0,0),r.up.set(0,1,0),r.lookAt(-1,0,0),s.up.set(0,0,-1),s.lookAt(0,1,0),a.up.set(0,0,1),a.lookAt(0,-1,0),o.up.set(0,1,0),o.lookAt(0,0,1),l.up.set(0,1,0),l.lookAt(0,0,-1);else if(e===Yl)i.up.set(0,-1,0),i.lookAt(-1,0,0),r.up.set(0,-1,0),r.lookAt(1,0,0),s.up.set(0,0,1),s.lookAt(0,1,0),a.up.set(0,0,-1),a.lookAt(0,-1,0),o.up.set(0,-1,0),o.lookAt(0,0,1),l.up.set(0,-1,0),l.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(const c of n)this.add(c),c.updateMatrixWorld()}update(e,n){this.parent===null&&this.updateMatrixWorld();const{renderTarget:i,activeMipmapLevel:r}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());const[s,a,o,l,c,h]=this.children,f=e.getRenderTarget(),u=e.getActiveCubeFace(),p=e.getActiveMipmapLevel(),g=e.xr.enabled;e.xr.enabled=!1;const S=i.texture.generateMipmaps;i.texture.generateMipmaps=!1;let v=!1;e.isWebGLRenderer===!0?v=e.state.buffers.depth.getReversed():v=e.reversedDepthBuffer,e.setRenderTarget(i,0,r),v&&e.autoClear===!1&&e.clearDepth(),e.render(n,s),e.setRenderTarget(i,1,r),v&&e.autoClear===!1&&e.clearDepth(),e.render(n,a),e.setRenderTarget(i,2,r),v&&e.autoClear===!1&&e.clearDepth(),e.render(n,o),e.setRenderTarget(i,3,r),v&&e.autoClear===!1&&e.clearDepth(),e.render(n,l),e.setRenderTarget(i,4,r),v&&e.autoClear===!1&&e.clearDepth(),e.render(n,c),i.texture.generateMipmaps=S,e.setRenderTarget(i,5,r),v&&e.autoClear===!1&&e.clearDepth(),e.render(n,h),e.setRenderTarget(f,u,p),e.xr.enabled=g,i.texture.needsPMREMUpdate=!0}}class A1 extends kn{constructor(e=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=e}}let C1=class{constructor(e=!0){this.autoStart=e,this.startTime=0,this.oldTime=0,this.elapsedTime=0,this.running=!1,We("Clock: This module has been deprecated. Please use THREE.Timer instead.")}start(){this.startTime=performance.now(),this.oldTime=this.startTime,this.elapsedTime=0,this.running=!0}stop(){this.getElapsedTime(),this.running=!1,this.autoStart=!1}getElapsedTime(){return this.getDelta(),this.elapsedTime}getDelta(){let e=0;if(this.autoStart&&!this.running)return this.start(),0;if(this.running){const n=performance.now();e=(n-this.oldTime)/1e3,this.oldTime=n,this.elapsedTime+=e}return e}};const Dh=class Dh{constructor(e,n,i,r){this.elements=[1,0,0,1],e!==void 0&&this.set(e,n,i,r)}identity(){return this.set(1,0,0,1),this}fromArray(e,n=0){for(let i=0;i<4;i++)this.elements[i]=e[i+n];return this}set(e,n,i,r){const s=this.elements;return s[0]=e,s[2]=n,s[1]=i,s[3]=r,this}};Dh.prototype.isMatrix2=!0;let Cm=Dh;function Rm(t,e,n,i){const r=R1(i);switch(n){case Fx:return t*e;case Bx:return t*e/r.components*r.byteLength;case hh:return t*e/r.components*r.byteLength;case Wr:return t*e*2/r.components*r.byteLength;case ph:return t*e*2/r.components*r.byteLength;case Ox:return t*e*3/r.components*r.byteLength;case Zn:return t*e*4/r.components*r.byteLength;case mh:return t*e*4/r.components*r.byteLength;case ml:case gl:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*8;case xl:case vl:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case Ld:case Id:return Math.max(t,16)*Math.max(e,8)/4;case Pd:case Dd:return Math.max(t,8)*Math.max(e,8)/2;case Ud:case kd:case Od:case Bd:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*8;case Fd:case jl:case zd:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case Vd:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case Hd:return Math.floor((t+4)/5)*Math.floor((e+3)/4)*16;case Gd:return Math.floor((t+4)/5)*Math.floor((e+4)/5)*16;case Wd:return Math.floor((t+5)/6)*Math.floor((e+4)/5)*16;case jd:return Math.floor((t+5)/6)*Math.floor((e+5)/6)*16;case Xd:return Math.floor((t+7)/8)*Math.floor((e+4)/5)*16;case $d:return Math.floor((t+7)/8)*Math.floor((e+5)/6)*16;case qd:return Math.floor((t+7)/8)*Math.floor((e+7)/8)*16;case Yd:return Math.floor((t+9)/10)*Math.floor((e+4)/5)*16;case Kd:return Math.floor((t+9)/10)*Math.floor((e+5)/6)*16;case Zd:return Math.floor((t+9)/10)*Math.floor((e+7)/8)*16;case Qd:return Math.floor((t+9)/10)*Math.floor((e+9)/10)*16;case Jd:return Math.floor((t+11)/12)*Math.floor((e+9)/10)*16;case ef:return Math.floor((t+11)/12)*Math.floor((e+11)/12)*16;case tf:case nf:case rf:return Math.ceil(t/4)*Math.ceil(e/4)*16;case sf:case af:return Math.ceil(t/4)*Math.ceil(e/4)*8;case Xl:case of:return Math.ceil(t/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${n} format.`)}function R1(t){switch(t){case Fn:case Dx:return{byteLength:1,components:1};case Za:case Ix:case Oi:return{byteLength:2,components:1};case dh:case fh:return{byteLength:2,components:4};case vi:case uh:case fi:return{byteLength:4,components:1};case Ux:case kx:return{byteLength:4,components:3}}throw new Error(`THREE.TextureUtils: Unknown texture type ${t}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:ch}}));typeof window<"u"&&(window.__THREE__?We("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=ch);/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */function Jx(){let t=null,e=!1,n=null,i=null;function r(s,a){n(s,a),i=t.requestAnimationFrame(r)}return{start:function(){e!==!0&&n!==null&&t!==null&&(i=t.requestAnimationFrame(r),e=!0)},stop:function(){t!==null&&t.cancelAnimationFrame(i),e=!1},setAnimationLoop:function(s){n=s},setContext:function(s){t=s}}}function N1(t){const e=new WeakMap;function n(o,l){const c=o.array,h=o.usage,f=c.byteLength,u=t.createBuffer();t.bindBuffer(l,u),t.bufferData(l,c,h),o.onUploadCallback();let p;if(c instanceof Float32Array)p=t.FLOAT;else if(typeof Float16Array<"u"&&c instanceof Float16Array)p=t.HALF_FLOAT;else if(c instanceof Uint16Array)o.isFloat16BufferAttribute?p=t.HALF_FLOAT:p=t.UNSIGNED_SHORT;else if(c instanceof Int16Array)p=t.SHORT;else if(c instanceof Uint32Array)p=t.UNSIGNED_INT;else if(c instanceof Int32Array)p=t.INT;else if(c instanceof Int8Array)p=t.BYTE;else if(c instanceof Uint8Array)p=t.UNSIGNED_BYTE;else if(c instanceof Uint8ClampedArray)p=t.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+c);return{buffer:u,type:p,bytesPerElement:c.BYTES_PER_ELEMENT,version:o.version,size:f}}function i(o,l,c){const h=l.array,f=l.updateRanges;if(t.bindBuffer(c,o),f.length===0)t.bufferSubData(c,0,h);else{f.sort((p,g)=>p.start-g.start);let u=0;for(let p=1;p<f.length;p++){const g=f[u],S=f[p];S.start<=g.start+g.count+1?g.count=Math.max(g.count,S.start+S.count-g.start):(++u,f[u]=S)}f.length=u+1;for(let p=0,g=f.length;p<g;p++){const S=f[p];t.bufferSubData(c,S.start*h.BYTES_PER_ELEMENT,h,S.start,S.count)}l.clearUpdateRanges()}l.onUploadCallback()}function r(o){return o.isInterleavedBufferAttribute&&(o=o.data),e.get(o)}function s(o){o.isInterleavedBufferAttribute&&(o=o.data);const l=e.get(o);l&&(t.deleteBuffer(l.buffer),e.delete(o))}function a(o,l){if(o.isInterleavedBufferAttribute&&(o=o.data),o.isGLBufferAttribute){const h=e.get(o);(!h||h.version<o.version)&&e.set(o,{buffer:o.buffer,type:o.type,bytesPerElement:o.elementSize,version:o.version});return}const c=e.get(o);if(c===void 0)e.set(o,n(o,l));else if(c.version<o.version){if(c.size!==o.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");i(c.buffer,o,l),c.version=o.version}}return{get:r,remove:s,update:a}}var P1=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,L1=`#ifdef USE_ALPHAHASH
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
#endif`,D1=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,I1=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,U1=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,k1=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,F1=`#ifdef USE_AOMAP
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
#endif`,O1=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,B1=`#ifdef USE_BATCHING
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
#endif`,z1=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,V1=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,H1=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,G1=`float G_BlinnPhong_Implicit( ) {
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
} // validated`,W1=`#ifdef USE_IRIDESCENCE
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
#endif`,j1=`#ifdef USE_BUMPMAP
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
#endif`,X1=`#if NUM_CLIPPING_PLANES > 0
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
#endif`,$1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,q1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,Y1=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,K1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#endif`,Z1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#endif`,Q1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec4 vColor;
#endif`,J1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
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
#endif`,eM=`#define PI 3.141592653589793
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
} // validated`,tM=`#ifdef ENVMAP_TYPE_CUBE_UV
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
#endif`,nM=`vec3 transformedNormal = objectNormal;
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
#endif`,iM=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,rM=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,sM=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,aM=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,oM="gl_FragColor = linearToOutputTexel( gl_FragColor );",lM=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,cM=`#ifdef USE_ENVMAP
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
#endif`,uM=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
#endif`,dM=`#ifdef USE_ENVMAP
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
#endif`,fM=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,hM=`#ifdef USE_ENVMAP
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
#endif`,pM=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,mM=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,gM=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,xM=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,vM=`#ifdef USE_GRADIENTMAP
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
}`,_M=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,yM=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,SM=`varying vec3 vViewPosition;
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
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,MM=`uniform bool receiveShadow;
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
#include <lightprobes_pars_fragment>`,wM=`#ifdef USE_ENVMAP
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
#endif`,EM=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,bM=`varying vec3 vViewPosition;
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
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,TM=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,AM=`varying vec3 vViewPosition;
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
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,CM=`PhysicalMaterial material;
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
#endif`,RM=`uniform sampler2D dfgLUT;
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
}`,NM=`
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
#endif`,PM=`#if defined( RE_IndirectDiffuse )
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
#endif`,LM=`#if defined( RE_IndirectDiffuse )
	#if defined( LAMBERT ) || defined( PHONG )
		irradiance += iblIrradiance;
	#endif
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,DM=`#ifdef USE_LIGHT_PROBES_GRID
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
#endif`,IM=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,UM=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,kM=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,FM=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,OM=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,BM=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,zM=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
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
#endif`,VM=`#if defined( USE_POINTS_UV )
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
#endif`,HM=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,GM=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,WM=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,jM=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,XM=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,$M=`#ifdef USE_MORPHTARGETS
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
#endif`,qM=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,YM=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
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
vec3 nonPerturbedNormal = normal;`,KM=`#ifdef USE_NORMALMAP_OBJECTSPACE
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
#endif`,ZM=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,QM=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,JM=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
		#ifdef FLIP_SIDED
			vBitangent = - vBitangent;
		#endif
	#endif
#endif`,ew=`#ifdef USE_NORMALMAP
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
#endif`,tw=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,nw=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,iw=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,rw=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,sw=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,aw=`vec3 packNormalToRGB( const in vec3 normal ) {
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
}`,ow=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,lw=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,cw=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,uw=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,dw=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,fw=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,hw=`#if NUM_SPOT_LIGHT_COORDS > 0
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
#endif`,pw=`#if NUM_SPOT_LIGHT_COORDS > 0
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
#endif`,mw=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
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
#endif`,gw=`float getShadowMask() {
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
}`,xw=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,vw=`#ifdef USE_SKINNING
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
#endif`,_w=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,yw=`#ifdef USE_SKINNING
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
#endif`,Sw=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,Mw=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,ww=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,Ew=`#ifndef saturate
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
vec3 CustomToneMapping( vec3 color ) { return color; }`,bw=`#ifdef USE_TRANSMISSION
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
#endif`,Tw=`#ifdef USE_TRANSMISSION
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
#endif`,Aw=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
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
#endif`,Cw=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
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
#endif`,Rw=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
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
#endif`,Nw=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const Pw=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,Lw=`uniform sampler2D t2D;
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
}`,Dw=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Iw=`#ifdef ENVMAP_TYPE_CUBE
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
}`,Uw=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,kw=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Fw=`#include <common>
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
}`,Ow=`#if DEPTH_PACKING == 3200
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
}`,Bw=`#define DISTANCE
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
}`,zw=`#define DISTANCE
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
}`,Vw=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,Hw=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Gw=`uniform float scale;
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
}`,Ww=`uniform vec3 diffuse;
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
}`,jw=`#include <common>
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
}`,Xw=`uniform vec3 diffuse;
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
}`,$w=`#define LAMBERT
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
}`,qw=`#define LAMBERT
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
}`,Yw=`#define MATCAP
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
}`,Kw=`#define MATCAP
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
}`,Zw=`#define NORMAL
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
}`,Qw=`#define NORMAL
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
}`,Jw=`#define PHONG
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
}`,eE=`#define PHONG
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
}`,tE=`#define STANDARD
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
}`,nE=`#define STANDARD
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
}`,iE=`#define TOON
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
}`,rE=`#define TOON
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
}`,sE=`uniform float size;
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
}`,aE=`uniform vec3 diffuse;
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
}`,oE=`#include <common>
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
}`,lE=`uniform vec3 color;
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
}`,cE=`uniform float rotation;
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
}`,uE=`uniform vec3 diffuse;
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
}`,Ze={alphahash_fragment:P1,alphahash_pars_fragment:L1,alphamap_fragment:D1,alphamap_pars_fragment:I1,alphatest_fragment:U1,alphatest_pars_fragment:k1,aomap_fragment:F1,aomap_pars_fragment:O1,batching_pars_vertex:B1,batching_vertex:z1,begin_vertex:V1,beginnormal_vertex:H1,bsdfs:G1,iridescence_fragment:W1,bumpmap_pars_fragment:j1,clipping_planes_fragment:X1,clipping_planes_pars_fragment:$1,clipping_planes_pars_vertex:q1,clipping_planes_vertex:Y1,color_fragment:K1,color_pars_fragment:Z1,color_pars_vertex:Q1,color_vertex:J1,common:eM,cube_uv_reflection_fragment:tM,defaultnormal_vertex:nM,displacementmap_pars_vertex:iM,displacementmap_vertex:rM,emissivemap_fragment:sM,emissivemap_pars_fragment:aM,colorspace_fragment:oM,colorspace_pars_fragment:lM,envmap_fragment:cM,envmap_common_pars_fragment:uM,envmap_pars_fragment:dM,envmap_pars_vertex:fM,envmap_physical_pars_fragment:wM,envmap_vertex:hM,fog_vertex:pM,fog_pars_vertex:mM,fog_fragment:gM,fog_pars_fragment:xM,gradientmap_pars_fragment:vM,lightmap_pars_fragment:_M,lights_lambert_fragment:yM,lights_lambert_pars_fragment:SM,lights_pars_begin:MM,lights_toon_fragment:EM,lights_toon_pars_fragment:bM,lights_phong_fragment:TM,lights_phong_pars_fragment:AM,lights_physical_fragment:CM,lights_physical_pars_fragment:RM,lights_fragment_begin:NM,lights_fragment_maps:PM,lights_fragment_end:LM,lightprobes_pars_fragment:DM,logdepthbuf_fragment:IM,logdepthbuf_pars_fragment:UM,logdepthbuf_pars_vertex:kM,logdepthbuf_vertex:FM,map_fragment:OM,map_pars_fragment:BM,map_particle_fragment:zM,map_particle_pars_fragment:VM,metalnessmap_fragment:HM,metalnessmap_pars_fragment:GM,morphinstance_vertex:WM,morphcolor_vertex:jM,morphnormal_vertex:XM,morphtarget_pars_vertex:$M,morphtarget_vertex:qM,normal_fragment_begin:YM,normal_fragment_maps:KM,normal_pars_fragment:ZM,normal_pars_vertex:QM,normal_vertex:JM,normalmap_pars_fragment:ew,clearcoat_normal_fragment_begin:tw,clearcoat_normal_fragment_maps:nw,clearcoat_pars_fragment:iw,iridescence_pars_fragment:rw,opaque_fragment:sw,packing:aw,premultiplied_alpha_fragment:ow,project_vertex:lw,dithering_fragment:cw,dithering_pars_fragment:uw,roughnessmap_fragment:dw,roughnessmap_pars_fragment:fw,shadowmap_pars_fragment:hw,shadowmap_pars_vertex:pw,shadowmap_vertex:mw,shadowmask_pars_fragment:gw,skinbase_vertex:xw,skinning_pars_vertex:vw,skinning_vertex:_w,skinnormal_vertex:yw,specularmap_fragment:Sw,specularmap_pars_fragment:Mw,tonemapping_fragment:ww,tonemapping_pars_fragment:Ew,transmission_fragment:bw,transmission_pars_fragment:Tw,uv_pars_fragment:Aw,uv_pars_vertex:Cw,uv_vertex:Rw,worldpos_vertex:Nw,background_vert:Pw,background_frag:Lw,backgroundCube_vert:Dw,backgroundCube_frag:Iw,cube_vert:Uw,cube_frag:kw,depth_vert:Fw,depth_frag:Ow,distance_vert:Bw,distance_frag:zw,equirect_vert:Vw,equirect_frag:Hw,linedashed_vert:Gw,linedashed_frag:Ww,meshbasic_vert:jw,meshbasic_frag:Xw,meshlambert_vert:$w,meshlambert_frag:qw,meshmatcap_vert:Yw,meshmatcap_frag:Kw,meshnormal_vert:Zw,meshnormal_frag:Qw,meshphong_vert:Jw,meshphong_frag:eE,meshphysical_vert:tE,meshphysical_frag:nE,meshtoon_vert:iE,meshtoon_frag:rE,points_vert:sE,points_frag:aE,shadow_vert:oE,shadow_frag:lE,sprite_vert:cE,sprite_frag:uE},Me={common:{diffuse:{value:new Je(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new $e},alphaMap:{value:null},alphaMapTransform:{value:new $e},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new $e}},envmap:{envMap:{value:null},envMapRotation:{value:new $e},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new $e}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new $e}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new $e},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new $e},normalScale:{value:new at(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new $e},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new $e}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new $e}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new $e}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new Je(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null},probesSH:{value:null},probesMin:{value:new z},probesMax:{value:new z},probesResolution:{value:new z}},points:{diffuse:{value:new Je(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new $e},alphaTest:{value:0},uvTransform:{value:new $e}},sprite:{diffuse:{value:new Je(16777215)},opacity:{value:1},center:{value:new at(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new $e},alphaMap:{value:null},alphaMapTransform:{value:new $e},alphaTest:{value:0}}},ci={basic:{uniforms:rn([Me.common,Me.specularmap,Me.envmap,Me.aomap,Me.lightmap,Me.fog]),vertexShader:Ze.meshbasic_vert,fragmentShader:Ze.meshbasic_frag},lambert:{uniforms:rn([Me.common,Me.specularmap,Me.envmap,Me.aomap,Me.lightmap,Me.emissivemap,Me.bumpmap,Me.normalmap,Me.displacementmap,Me.fog,Me.lights,{emissive:{value:new Je(0)},envMapIntensity:{value:1}}]),vertexShader:Ze.meshlambert_vert,fragmentShader:Ze.meshlambert_frag},phong:{uniforms:rn([Me.common,Me.specularmap,Me.envmap,Me.aomap,Me.lightmap,Me.emissivemap,Me.bumpmap,Me.normalmap,Me.displacementmap,Me.fog,Me.lights,{emissive:{value:new Je(0)},specular:{value:new Je(1118481)},shininess:{value:30},envMapIntensity:{value:1}}]),vertexShader:Ze.meshphong_vert,fragmentShader:Ze.meshphong_frag},standard:{uniforms:rn([Me.common,Me.envmap,Me.aomap,Me.lightmap,Me.emissivemap,Me.bumpmap,Me.normalmap,Me.displacementmap,Me.roughnessmap,Me.metalnessmap,Me.fog,Me.lights,{emissive:{value:new Je(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:Ze.meshphysical_vert,fragmentShader:Ze.meshphysical_frag},toon:{uniforms:rn([Me.common,Me.aomap,Me.lightmap,Me.emissivemap,Me.bumpmap,Me.normalmap,Me.displacementmap,Me.gradientmap,Me.fog,Me.lights,{emissive:{value:new Je(0)}}]),vertexShader:Ze.meshtoon_vert,fragmentShader:Ze.meshtoon_frag},matcap:{uniforms:rn([Me.common,Me.bumpmap,Me.normalmap,Me.displacementmap,Me.fog,{matcap:{value:null}}]),vertexShader:Ze.meshmatcap_vert,fragmentShader:Ze.meshmatcap_frag},points:{uniforms:rn([Me.points,Me.fog]),vertexShader:Ze.points_vert,fragmentShader:Ze.points_frag},dashed:{uniforms:rn([Me.common,Me.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:Ze.linedashed_vert,fragmentShader:Ze.linedashed_frag},depth:{uniforms:rn([Me.common,Me.displacementmap]),vertexShader:Ze.depth_vert,fragmentShader:Ze.depth_frag},normal:{uniforms:rn([Me.common,Me.bumpmap,Me.normalmap,Me.displacementmap,{opacity:{value:1}}]),vertexShader:Ze.meshnormal_vert,fragmentShader:Ze.meshnormal_frag},sprite:{uniforms:rn([Me.sprite,Me.fog]),vertexShader:Ze.sprite_vert,fragmentShader:Ze.sprite_frag},background:{uniforms:{uvTransform:{value:new $e},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:Ze.background_vert,fragmentShader:Ze.background_frag},backgroundCube:{uniforms:{envMap:{value:null},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new $e}},vertexShader:Ze.backgroundCube_vert,fragmentShader:Ze.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:Ze.cube_vert,fragmentShader:Ze.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:Ze.equirect_vert,fragmentShader:Ze.equirect_frag},distance:{uniforms:rn([Me.common,Me.displacementmap,{referencePosition:{value:new z},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:Ze.distance_vert,fragmentShader:Ze.distance_frag},shadow:{uniforms:rn([Me.lights,Me.fog,{color:{value:new Je(0)},opacity:{value:1}}]),vertexShader:Ze.shadow_vert,fragmentShader:Ze.shadow_frag}};ci.physical={uniforms:rn([ci.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new $e},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new $e},clearcoatNormalScale:{value:new at(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new $e},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new $e},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new $e},sheen:{value:0},sheenColor:{value:new Je(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new $e},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new $e},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new $e},transmissionSamplerSize:{value:new at},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new $e},attenuationDistance:{value:0},attenuationColor:{value:new Je(0)},specularColor:{value:new Je(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new $e},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new $e},anisotropyVector:{value:new at},anisotropyMap:{value:null},anisotropyMapTransform:{value:new $e}}]),vertexShader:Ze.meshphysical_vert,fragmentShader:Ze.meshphysical_frag};const Jo={r:0,b:0,g:0},dE=new Pt,ev=new $e;ev.set(-1,0,0,0,1,0,0,0,1);function fE(t,e,n,i,r,s){const a=new Je(0);let o=r===!0?0:1,l,c,h=null,f=0,u=null;function p(x){let y=x.isScene===!0?x.background:null;if(y&&y.isTexture){const M=x.backgroundBlurriness>0;y=e.get(y,M)}return y}function g(x){let y=!1;const M=p(x);M===null?v(a,o):M&&M.isColor&&(v(M,1),y=!0);const E=t.xr.getEnvironmentBlendMode();E==="additive"?n.buffers.color.setClear(0,0,0,1,s):E==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,s),(t.autoClear||y)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),t.clear(t.autoClearColor,t.autoClearDepth,t.autoClearStencil))}function S(x,y){const M=p(y);M&&(M.isCubeTexture||M.mapping===mc)?(c===void 0&&(c=new zn(new co(1,1,1),new _i({name:"BackgroundCubeMaterial",uniforms:Xs(ci.backgroundCube.uniforms),vertexShader:ci.backgroundCube.vertexShader,fragmentShader:ci.backgroundCube.fragmentShader,side:gn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),c.geometry.deleteAttribute("normal"),c.geometry.deleteAttribute("uv"),c.onBeforeRender=function(E,b,C){this.matrixWorld.copyPosition(C.matrixWorld)},Object.defineProperty(c.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),i.update(c)),c.material.uniforms.envMap.value=M,c.material.uniforms.backgroundBlurriness.value=y.backgroundBlurriness,c.material.uniforms.backgroundIntensity.value=y.backgroundIntensity,c.material.uniforms.backgroundRotation.value.setFromMatrix4(dE.makeRotationFromEuler(y.backgroundRotation)).transpose(),M.isCubeTexture&&M.isRenderTargetTexture===!1&&c.material.uniforms.backgroundRotation.value.premultiply(ev),c.material.toneMapped=st.getTransfer(M.colorSpace)!==dt,(h!==M||f!==M.version||u!==t.toneMapping)&&(c.material.needsUpdate=!0,h=M,f=M.version,u=t.toneMapping),c.layers.enableAll(),x.unshift(c,c.geometry,c.material,0,0,null)):M&&M.isTexture&&(l===void 0&&(l=new zn(new xc(2,2),new _i({name:"BackgroundMaterial",uniforms:Xs(ci.background.uniforms),vertexShader:ci.background.vertexShader,fragmentShader:ci.background.fragmentShader,side:gr,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute("normal"),Object.defineProperty(l.material,"map",{get:function(){return this.uniforms.t2D.value}}),i.update(l)),l.material.uniforms.t2D.value=M,l.material.uniforms.backgroundIntensity.value=y.backgroundIntensity,l.material.toneMapped=st.getTransfer(M.colorSpace)!==dt,M.matrixAutoUpdate===!0&&M.updateMatrix(),l.material.uniforms.uvTransform.value.copy(M.matrix),(h!==M||f!==M.version||u!==t.toneMapping)&&(l.material.needsUpdate=!0,h=M,f=M.version,u=t.toneMapping),l.layers.enableAll(),x.unshift(l,l.geometry,l.material,0,0,null))}function v(x,y){x.getRGB(Jo,Kx(t)),n.buffers.color.setClear(Jo.r,Jo.g,Jo.b,y,s)}function d(){c!==void 0&&(c.geometry.dispose(),c.material.dispose(),c=void 0),l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0)}return{getClearColor:function(){return a},setClearColor:function(x,y=1){a.set(x),o=y,v(a,o)},getClearAlpha:function(){return o},setClearAlpha:function(x){o=x,v(a,o)},render:g,addToRenderList:S,dispose:d}}function hE(t,e){const n=t.getParameter(t.MAX_VERTEX_ATTRIBS),i={},r=u(null);let s=r,a=!1;function o(T,D,V,G,k){let Z=!1;const B=f(T,G,V,D);s!==B&&(s=B,c(s.object)),Z=p(T,G,V,k),Z&&g(T,G,V,k),k!==null&&e.update(k,t.ELEMENT_ARRAY_BUFFER),(Z||a)&&(a=!1,M(T,D,V,G),k!==null&&t.bindBuffer(t.ELEMENT_ARRAY_BUFFER,e.get(k).buffer))}function l(){return t.createVertexArray()}function c(T){return t.bindVertexArray(T)}function h(T){return t.deleteVertexArray(T)}function f(T,D,V,G){const k=G.wireframe===!0;let Z=i[D.id];Z===void 0&&(Z={},i[D.id]=Z);const B=T.isInstancedMesh===!0?T.id:0;let U=Z[B];U===void 0&&(U={},Z[B]=U);let q=U[V.id];q===void 0&&(q={},U[V.id]=q);let ne=q[k];return ne===void 0&&(ne=u(l()),q[k]=ne),ne}function u(T){const D=[],V=[],G=[];for(let k=0;k<n;k++)D[k]=0,V[k]=0,G[k]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:D,enabledAttributes:V,attributeDivisors:G,object:T,attributes:{},index:null}}function p(T,D,V,G){const k=s.attributes,Z=D.attributes;let B=0;const U=V.getAttributes();for(const q in U)if(U[q].location>=0){const ce=k[q];let ue=Z[q];if(ue===void 0&&(q==="instanceMatrix"&&T.instanceMatrix&&(ue=T.instanceMatrix),q==="instanceColor"&&T.instanceColor&&(ue=T.instanceColor)),ce===void 0||ce.attribute!==ue||ue&&ce.data!==ue.data)return!0;B++}return s.attributesNum!==B||s.index!==G}function g(T,D,V,G){const k={},Z=D.attributes;let B=0;const U=V.getAttributes();for(const q in U)if(U[q].location>=0){let ce=Z[q];ce===void 0&&(q==="instanceMatrix"&&T.instanceMatrix&&(ce=T.instanceMatrix),q==="instanceColor"&&T.instanceColor&&(ce=T.instanceColor));const ue={};ue.attribute=ce,ce&&ce.data&&(ue.data=ce.data),k[q]=ue,B++}s.attributes=k,s.attributesNum=B,s.index=G}function S(){const T=s.newAttributes;for(let D=0,V=T.length;D<V;D++)T[D]=0}function v(T){d(T,0)}function d(T,D){const V=s.newAttributes,G=s.enabledAttributes,k=s.attributeDivisors;V[T]=1,G[T]===0&&(t.enableVertexAttribArray(T),G[T]=1),k[T]!==D&&(t.vertexAttribDivisor(T,D),k[T]=D)}function x(){const T=s.newAttributes,D=s.enabledAttributes;for(let V=0,G=D.length;V<G;V++)D[V]!==T[V]&&(t.disableVertexAttribArray(V),D[V]=0)}function y(T,D,V,G,k,Z,B){B===!0?t.vertexAttribIPointer(T,D,V,k,Z):t.vertexAttribPointer(T,D,V,G,k,Z)}function M(T,D,V,G){S();const k=G.attributes,Z=V.getAttributes(),B=D.defaultAttributeValues;for(const U in Z){const q=Z[U];if(q.location>=0){let ne=k[U];if(ne===void 0&&(U==="instanceMatrix"&&T.instanceMatrix&&(ne=T.instanceMatrix),U==="instanceColor"&&T.instanceColor&&(ne=T.instanceColor)),ne!==void 0){const ce=ne.normalized,ue=ne.itemSize,Le=e.get(ne);if(Le===void 0)continue;const Ye=Le.buffer,Be=Le.type,Q=Le.bytesPerElement,se=Be===t.INT||Be===t.UNSIGNED_INT||ne.gpuType===uh;if(ne.isInterleavedBufferAttribute){const ae=ne.data,fe=ae.stride,Ae=ne.offset;if(ae.isInstancedInterleavedBuffer){for(let ge=0;ge<q.locationSize;ge++)d(q.location+ge,ae.meshPerAttribute);T.isInstancedMesh!==!0&&G._maxInstanceCount===void 0&&(G._maxInstanceCount=ae.meshPerAttribute*ae.count)}else for(let ge=0;ge<q.locationSize;ge++)v(q.location+ge);t.bindBuffer(t.ARRAY_BUFFER,Ye);for(let ge=0;ge<q.locationSize;ge++)y(q.location+ge,ue/q.locationSize,Be,ce,fe*Q,(Ae+ue/q.locationSize*ge)*Q,se)}else{if(ne.isInstancedBufferAttribute){for(let ae=0;ae<q.locationSize;ae++)d(q.location+ae,ne.meshPerAttribute);T.isInstancedMesh!==!0&&G._maxInstanceCount===void 0&&(G._maxInstanceCount=ne.meshPerAttribute*ne.count)}else for(let ae=0;ae<q.locationSize;ae++)v(q.location+ae);t.bindBuffer(t.ARRAY_BUFFER,Ye);for(let ae=0;ae<q.locationSize;ae++)y(q.location+ae,ue/q.locationSize,Be,ce,ue*Q,ue/q.locationSize*ae*Q,se)}}else if(B!==void 0){const ce=B[U];if(ce!==void 0)switch(ce.length){case 2:t.vertexAttrib2fv(q.location,ce);break;case 3:t.vertexAttrib3fv(q.location,ce);break;case 4:t.vertexAttrib4fv(q.location,ce);break;default:t.vertexAttrib1fv(q.location,ce)}}}}x()}function E(){R();for(const T in i){const D=i[T];for(const V in D){const G=D[V];for(const k in G){const Z=G[k];for(const B in Z)h(Z[B].object),delete Z[B];delete G[k]}}delete i[T]}}function b(T){if(i[T.id]===void 0)return;const D=i[T.id];for(const V in D){const G=D[V];for(const k in G){const Z=G[k];for(const B in Z)h(Z[B].object),delete Z[B];delete G[k]}}delete i[T.id]}function C(T){for(const D in i){const V=i[D];for(const G in V){const k=V[G];if(k[T.id]===void 0)continue;const Z=k[T.id];for(const B in Z)h(Z[B].object),delete Z[B];delete k[T.id]}}}function _(T){for(const D in i){const V=i[D],G=T.isInstancedMesh===!0?T.id:0,k=V[G];if(k!==void 0){for(const Z in k){const B=k[Z];for(const U in B)h(B[U].object),delete B[U];delete k[Z]}delete V[G],Object.keys(V).length===0&&delete i[D]}}}function R(){L(),a=!0,s!==r&&(s=r,c(s.object))}function L(){r.geometry=null,r.program=null,r.wireframe=!1}return{setup:o,reset:R,resetDefaultState:L,dispose:E,releaseStatesOfGeometry:b,releaseStatesOfObject:_,releaseStatesOfProgram:C,initAttributes:S,enableAttribute:v,disableUnusedAttributes:x}}function pE(t,e,n){let i;function r(l){i=l}function s(l,c){t.drawArrays(i,l,c),n.update(c,i,1)}function a(l,c,h){h!==0&&(t.drawArraysInstanced(i,l,c,h),n.update(c,i,h))}function o(l,c,h){if(h===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(i,l,0,c,0,h);let u=0;for(let p=0;p<h;p++)u+=c[p];n.update(u,i,1)}this.setMode=r,this.render=s,this.renderInstances=a,this.renderMultiDraw=o}function mE(t,e,n,i){let r;function s(){if(r!==void 0)return r;if(e.has("EXT_texture_filter_anisotropic")===!0){const C=e.get("EXT_texture_filter_anisotropic");r=t.getParameter(C.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else r=0;return r}function a(C){return!(C!==Zn&&i.convert(C)!==t.getParameter(t.IMPLEMENTATION_COLOR_READ_FORMAT))}function o(C){const _=C===Oi&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(C!==Fn&&i.convert(C)!==t.getParameter(t.IMPLEMENTATION_COLOR_READ_TYPE)&&C!==fi&&!_)}function l(C){if(C==="highp"){if(t.getShaderPrecisionFormat(t.VERTEX_SHADER,t.HIGH_FLOAT).precision>0&&t.getShaderPrecisionFormat(t.FRAGMENT_SHADER,t.HIGH_FLOAT).precision>0)return"highp";C="mediump"}return C==="mediump"&&t.getShaderPrecisionFormat(t.VERTEX_SHADER,t.MEDIUM_FLOAT).precision>0&&t.getShaderPrecisionFormat(t.FRAGMENT_SHADER,t.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let c=n.precision!==void 0?n.precision:"highp";const h=l(c);h!==c&&(We("WebGLRenderer:",c,"not supported, using",h,"instead."),c=h);const f=n.logarithmicDepthBuffer===!0,u=n.reversedDepthBuffer===!0&&e.has("EXT_clip_control");n.reversedDepthBuffer===!0&&u===!1&&We("WebGLRenderer: Unable to use reversed depth buffer due to missing EXT_clip_control extension. Fallback to default depth buffer.");const p=t.getParameter(t.MAX_TEXTURE_IMAGE_UNITS),g=t.getParameter(t.MAX_VERTEX_TEXTURE_IMAGE_UNITS),S=t.getParameter(t.MAX_TEXTURE_SIZE),v=t.getParameter(t.MAX_CUBE_MAP_TEXTURE_SIZE),d=t.getParameter(t.MAX_VERTEX_ATTRIBS),x=t.getParameter(t.MAX_VERTEX_UNIFORM_VECTORS),y=t.getParameter(t.MAX_VARYING_VECTORS),M=t.getParameter(t.MAX_FRAGMENT_UNIFORM_VECTORS),E=t.getParameter(t.MAX_SAMPLES),b=t.getParameter(t.SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:s,getMaxPrecision:l,textureFormatReadable:a,textureTypeReadable:o,precision:c,logarithmicDepthBuffer:f,reversedDepthBuffer:u,maxTextures:p,maxVertexTextures:g,maxTextureSize:S,maxCubemapSize:v,maxAttributes:d,maxVertexUniforms:x,maxVaryings:y,maxFragmentUniforms:M,maxSamples:E,samples:b}}function gE(t){const e=this;let n=null,i=0,r=!1,s=!1;const a=new Ar,o=new $e,l={value:null,needsUpdate:!1};this.uniform=l,this.numPlanes=0,this.numIntersection=0,this.init=function(f,u){const p=f.length!==0||u||i!==0||r;return r=u,i=f.length,p},this.beginShadows=function(){s=!0,h(null)},this.endShadows=function(){s=!1},this.setGlobalState=function(f,u){n=h(f,u,0)},this.setState=function(f,u,p){const g=f.clippingPlanes,S=f.clipIntersection,v=f.clipShadows,d=t.get(f);if(!r||g===null||g.length===0||s&&!v)s?h(null):c();else{const x=s?0:i,y=x*4;let M=d.clippingState||null;l.value=M,M=h(g,u,y,p);for(let E=0;E!==y;++E)M[E]=n[E];d.clippingState=M,this.numIntersection=S?this.numPlanes:0,this.numPlanes+=x}};function c(){l.value!==n&&(l.value=n,l.needsUpdate=i>0),e.numPlanes=i,e.numIntersection=0}function h(f,u,p,g){const S=f!==null?f.length:0;let v=null;if(S!==0){if(v=l.value,g!==!0||v===null){const d=p+S*4,x=u.matrixWorldInverse;o.getNormalMatrix(x),(v===null||v.length<d)&&(v=new Float32Array(d));for(let y=0,M=p;y!==S;++y,M+=4)a.copy(f[y]).applyMatrix4(x,o),a.normal.toArray(v,M),v[M+3]=a.constant}l.value=v,l.needsUpdate=!0}return e.numPlanes=S,e.numIntersection=0,v}}const sr=4,Nm=[.125,.215,.35,.446,.526,.582],Nr=20,xE=256,fa=new Qx,Pm=new Je;let yu=null,Su=0,Mu=0,wu=!1;const vE=new z;class Lm{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._sizeLods=[],this._sigmas=[],this._lodMeshes=[],this._backgroundBox=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._blurMaterial=null,this._ggxMaterial=null}fromScene(e,n=0,i=.1,r=100,s={}){const{size:a=256,position:o=vE}=s;yu=this._renderer.getRenderTarget(),Su=this._renderer.getActiveCubeFace(),Mu=this._renderer.getActiveMipmapLevel(),wu=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(a);const l=this._allocateTargets();return l.depthBuffer=!0,this._sceneToCubeUV(e,i,r,l,o),n>0&&this._blur(l,0,0,n),this._applyPMREM(l),this._cleanup(l),l}fromEquirectangular(e,n=null){return this._fromTexture(e,n)}fromCubemap(e,n=null){return this._fromTexture(e,n)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=Um(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Im(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose(),this._backgroundBox!==null&&(this._backgroundBox.geometry.dispose(),this._backgroundBox.material.dispose())}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._ggxMaterial!==null&&this._ggxMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodMeshes.length;e++)this._lodMeshes[e].geometry.dispose()}_cleanup(e){this._renderer.setRenderTarget(yu,Su,Mu),this._renderer.xr.enabled=wu,e.scissorTest=!1,fs(e,0,0,e.width,e.height)}_fromTexture(e,n){e.mapping===Gr||e.mapping===Ws?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),yu=this._renderer.getRenderTarget(),Su=this._renderer.getActiveCubeFace(),Mu=this._renderer.getActiveMipmapLevel(),wu=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const i=n||this._allocateTargets();return this._textureToCubeUV(e,i),this._applyPMREM(i),this._cleanup(i),i}_allocateTargets(){const e=3*Math.max(this._cubeSize,112),n=4*this._cubeSize,i={magFilter:Jt,minFilter:Jt,generateMipmaps:!1,type:Oi,format:Zn,colorSpace:$l,depthBuffer:!1},r=Dm(e,n,i);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==n){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=Dm(e,n,i);const{_lodMax:s}=this;({lodMeshes:this._lodMeshes,sizeLods:this._sizeLods,sigmas:this._sigmas}=_E(s)),this._blurMaterial=SE(s,e,n),this._ggxMaterial=yE(s,e,n)}return r}_compileMaterial(e){const n=new zn(new ln,e);this._renderer.compile(n,fa)}_sceneToCubeUV(e,n,i,r,s){const l=new kn(90,1,n,i),c=[1,-1,1,1,1,1],h=[1,1,1,-1,-1,-1],f=this._renderer,u=f.autoClear,p=f.toneMapping;f.getClearColor(Pm),f.toneMapping=gi,f.autoClear=!1,f.state.buffers.depth.getReversed()&&(f.setRenderTarget(r),f.clearDepth(),f.setRenderTarget(null)),this._backgroundBox===null&&(this._backgroundBox=new zn(new co,new Da({name:"PMREM.Background",side:gn,depthWrite:!1,depthTest:!1})));const S=this._backgroundBox,v=S.material;let d=!1;const x=e.background;x?x.isColor&&(v.color.copy(x),e.background=null,d=!0):(v.color.copy(Pm),d=!0);for(let y=0;y<6;y++){const M=y%3;M===0?(l.up.set(0,c[y],0),l.position.set(s.x,s.y,s.z),l.lookAt(s.x+h[y],s.y,s.z)):M===1?(l.up.set(0,0,c[y]),l.position.set(s.x,s.y,s.z),l.lookAt(s.x,s.y+h[y],s.z)):(l.up.set(0,c[y],0),l.position.set(s.x,s.y,s.z),l.lookAt(s.x,s.y,s.z+h[y]));const E=this._cubeSize;fs(r,M*E,y>2?E:0,E,E),f.setRenderTarget(r),d&&f.render(S,l),f.render(e,l)}f.toneMapping=p,f.autoClear=u,e.background=x}_textureToCubeUV(e,n){const i=this._renderer,r=e.mapping===Gr||e.mapping===Ws;r?(this._cubemapMaterial===null&&(this._cubemapMaterial=Um()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=Im());const s=r?this._cubemapMaterial:this._equirectMaterial,a=this._lodMeshes[0];a.material=s;const o=s.uniforms;o.envMap.value=e;const l=this._cubeSize;fs(n,0,0,3*l,2*l),i.setRenderTarget(n),i.render(a,fa)}_applyPMREM(e){const n=this._renderer,i=n.autoClear;n.autoClear=!1;const r=this._lodMeshes.length;for(let s=1;s<r;s++)this._applyGGXFilter(e,s-1,s);n.autoClear=i}_applyGGXFilter(e,n,i){const r=this._renderer,s=this._pingPongRenderTarget,a=this._ggxMaterial,o=this._lodMeshes[i];o.material=a;const l=a.uniforms,c=i/(this._lodMeshes.length-1),h=n/(this._lodMeshes.length-1),f=Math.sqrt(c*c-h*h),u=0+c*1.25,p=f*u,{_lodMax:g}=this,S=this._sizeLods[i],v=3*S*(i>g-sr?i-g+sr:0),d=4*(this._cubeSize-S);l.envMap.value=e.texture,l.roughness.value=p,l.mipInt.value=g-n,fs(s,v,d,3*S,2*S),r.setRenderTarget(s),r.render(o,fa),l.envMap.value=s.texture,l.roughness.value=0,l.mipInt.value=g-i,fs(e,v,d,3*S,2*S),r.setRenderTarget(e),r.render(o,fa)}_blur(e,n,i,r,s){const a=this._pingPongRenderTarget;this._halfBlur(e,a,n,i,r,"latitudinal",s),this._halfBlur(a,e,i,i,r,"longitudinal",s)}_halfBlur(e,n,i,r,s,a,o){const l=this._renderer,c=this._blurMaterial;a!=="latitudinal"&&a!=="longitudinal"&&lt("blur direction must be either latitudinal or longitudinal!");const h=3,f=this._lodMeshes[r];f.material=c;const u=c.uniforms,p=this._sizeLods[i]-1,g=isFinite(s)?Math.PI/(2*p):2*Math.PI/(2*Nr-1),S=s/g,v=isFinite(s)?1+Math.floor(h*S):Nr;v>Nr&&We(`sigmaRadians, ${s}, is too large and will clip, as it requested ${v} samples when the maximum is set to ${Nr}`);const d=[];let x=0;for(let C=0;C<Nr;++C){const _=C/S,R=Math.exp(-_*_/2);d.push(R),C===0?x+=R:C<v&&(x+=2*R)}for(let C=0;C<d.length;C++)d[C]=d[C]/x;u.envMap.value=e.texture,u.samples.value=v,u.weights.value=d,u.latitudinal.value=a==="latitudinal",o&&(u.poleAxis.value=o);const{_lodMax:y}=this;u.dTheta.value=g,u.mipInt.value=y-i;const M=this._sizeLods[r],E=3*M*(r>y-sr?r-y+sr:0),b=4*(this._cubeSize-M);fs(n,E,b,3*M,2*M),l.setRenderTarget(n),l.render(f,fa)}}function _E(t){const e=[],n=[],i=[];let r=t;const s=t-sr+1+Nm.length;for(let a=0;a<s;a++){const o=Math.pow(2,r);e.push(o);let l=1/o;a>t-sr?l=Nm[a-t+sr-1]:a===0&&(l=0),n.push(l);const c=1/(o-2),h=-c,f=1+c,u=[h,h,f,h,f,f,h,h,f,f,h,f],p=6,g=6,S=3,v=2,d=1,x=new Float32Array(S*g*p),y=new Float32Array(v*g*p),M=new Float32Array(d*g*p);for(let b=0;b<p;b++){const C=b%3*2/3-1,_=b>2?0:-1,R=[C,_,0,C+2/3,_,0,C+2/3,_+1,0,C,_,0,C+2/3,_+1,0,C,_+1,0];x.set(R,S*g*b),y.set(u,v*g*b);const L=[b,b,b,b,b,b];M.set(L,d*g*b)}const E=new ln;E.setAttribute("position",new bn(x,S)),E.setAttribute("uv",new bn(y,v)),E.setAttribute("faceIndex",new bn(M,d)),i.push(new zn(E,null)),r>sr&&r--}return{lodMeshes:i,sizeLods:e,sigmas:n}}function Dm(t,e,n){const i=new xi(t,e,n);return i.texture.mapping=mc,i.texture.name="PMREM.cubeUv",i.scissorTest=!0,i}function fs(t,e,n,i,r){t.viewport.set(e,n,i,r),t.scissor.set(e,n,i,r)}function yE(t,e,n){return new _i({name:"PMREMGGXConvolution",defines:{GGX_SAMPLES:xE,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/n,CUBEUV_MAX_MIP:`${t}.0`},uniforms:{envMap:{value:null},roughness:{value:0},mipInt:{value:0}},vertexShader:vc(),fragmentShader:`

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
		`,blending:Li,depthTest:!1,depthWrite:!1})}function SE(t,e,n){const i=new Float32Array(Nr),r=new z(0,1,0);return new _i({name:"SphericalGaussianBlur",defines:{n:Nr,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/n,CUBEUV_MAX_MIP:`${t}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:i},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:r}},vertexShader:vc(),fragmentShader:`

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
		`,blending:Li,depthTest:!1,depthWrite:!1})}function Im(){return new _i({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:vc(),fragmentShader:`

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
		`,blending:Li,depthTest:!1,depthWrite:!1})}function Um(){return new _i({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:vc(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:Li,depthTest:!1,depthWrite:!1})}function vc(){return`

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
	`}class tv extends xi{constructor(e=1,n={}){super(e,e,n),this.isWebGLCubeRenderTarget=!0;const i={width:e,height:e,depth:1},r=[i,i,i,i,i,i];this.texture=new qx(r),this._setTextureOptions(n),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(e,n){this.texture.type=n.type,this.texture.colorSpace=n.colorSpace,this.texture.generateMipmaps=n.generateMipmaps,this.texture.minFilter=n.minFilter,this.texture.magFilter=n.magFilter;const i={uniforms:{tEquirect:{value:null}},vertexShader:`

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
			`},r=new co(5,5,5),s=new _i({name:"CubemapFromEquirect",uniforms:Xs(i.uniforms),vertexShader:i.vertexShader,fragmentShader:i.fragmentShader,side:gn,blending:Li});s.uniforms.tEquirect.value=n;const a=new zn(r,s),o=n.minFilter;return n.minFilter===Ir&&(n.minFilter=Jt),new T1(1,10,this).update(e,a),n.minFilter=o,a.geometry.dispose(),a.material.dispose(),this}clear(e,n=!0,i=!0,r=!0){const s=e.getRenderTarget();for(let a=0;a<6;a++)e.setRenderTarget(this,a),e.clear(n,i,r);e.setRenderTarget(s)}}function ME(t){let e=new WeakMap,n=new WeakMap,i=null;function r(u,p=!1){return u==null?null:p?a(u):s(u)}function s(u){if(u&&u.isTexture){const p=u.mapping;if(p===qc||p===Yc)if(e.has(u)){const g=e.get(u).texture;return o(g,u.mapping)}else{const g=u.image;if(g&&g.height>0){const S=new tv(g.height);return S.fromEquirectangularTexture(t,u),e.set(u,S),u.addEventListener("dispose",c),o(S.texture,u.mapping)}else return null}}return u}function a(u){if(u&&u.isTexture){const p=u.mapping,g=p===qc||p===Yc,S=p===Gr||p===Ws;if(g||S){let v=n.get(u);const d=v!==void 0?v.texture.pmremVersion:0;if(u.isRenderTargetTexture&&u.pmremVersion!==d)return i===null&&(i=new Lm(t)),v=g?i.fromEquirectangular(u,v):i.fromCubemap(u,v),v.texture.pmremVersion=u.pmremVersion,n.set(u,v),v.texture;if(v!==void 0)return v.texture;{const x=u.image;return g&&x&&x.height>0||S&&x&&l(x)?(i===null&&(i=new Lm(t)),v=g?i.fromEquirectangular(u):i.fromCubemap(u),v.texture.pmremVersion=u.pmremVersion,n.set(u,v),u.addEventListener("dispose",h),v.texture):null}}}return u}function o(u,p){return p===qc?u.mapping=Gr:p===Yc&&(u.mapping=Ws),u}function l(u){let p=0;const g=6;for(let S=0;S<g;S++)u[S]!==void 0&&p++;return p===g}function c(u){const p=u.target;p.removeEventListener("dispose",c);const g=e.get(p);g!==void 0&&(e.delete(p),g.dispose())}function h(u){const p=u.target;p.removeEventListener("dispose",h);const g=n.get(p);g!==void 0&&(n.delete(p),g.dispose())}function f(){e=new WeakMap,n=new WeakMap,i!==null&&(i.dispose(),i=null)}return{get:r,dispose:f}}function wE(t){const e={};function n(i){if(e[i]!==void 0)return e[i];const r=t.getExtension(i);return e[i]=r,r}return{has:function(i){return n(i)!==null},init:function(){n("EXT_color_buffer_float"),n("WEBGL_clip_cull_distance"),n("OES_texture_float_linear"),n("EXT_color_buffer_half_float"),n("WEBGL_multisampled_render_to_texture"),n("WEBGL_render_shared_exponent")},get:function(i){const r=n(i);return r===null&&Is("WebGLRenderer: "+i+" extension not supported."),r}}}function EE(t,e,n,i){const r={},s=new WeakMap;function a(f){const u=f.target;u.index!==null&&e.remove(u.index);for(const g in u.attributes)e.remove(u.attributes[g]);u.removeEventListener("dispose",a),delete r[u.id];const p=s.get(u);p&&(e.remove(p),s.delete(u)),i.releaseStatesOfGeometry(u),u.isInstancedBufferGeometry===!0&&delete u._maxInstanceCount,n.memory.geometries--}function o(f,u){return r[u.id]===!0||(u.addEventListener("dispose",a),r[u.id]=!0,n.memory.geometries++),u}function l(f){const u=f.attributes;for(const p in u)e.update(u[p],t.ARRAY_BUFFER)}function c(f){const u=[],p=f.index,g=f.attributes.position;let S=0;if(g===void 0)return;if(p!==null){const x=p.array;S=p.version;for(let y=0,M=x.length;y<M;y+=3){const E=x[y+0],b=x[y+1],C=x[y+2];u.push(E,b,b,C,C,E)}}else{const x=g.array;S=g.version;for(let y=0,M=x.length/3-1;y<M;y+=3){const E=y+0,b=y+1,C=y+2;u.push(E,b,b,C,C,E)}}const v=new(g.count>=65535?jx:Wx)(u,1);v.version=S;const d=s.get(f);d&&e.remove(d),s.set(f,v)}function h(f){const u=s.get(f);if(u){const p=f.index;p!==null&&u.version<p.version&&c(f)}else c(f);return s.get(f)}return{get:o,update:l,getWireframeAttribute:h}}function bE(t,e,n){let i;function r(f){i=f}let s,a;function o(f){s=f.type,a=f.bytesPerElement}function l(f,u){t.drawElements(i,u,s,f*a),n.update(u,i,1)}function c(f,u,p){p!==0&&(t.drawElementsInstanced(i,u,s,f*a,p),n.update(u,i,p))}function h(f,u,p){if(p===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(i,u,0,s,f,0,p);let S=0;for(let v=0;v<p;v++)S+=u[v];n.update(S,i,1)}this.setMode=r,this.setIndex=o,this.render=l,this.renderInstances=c,this.renderMultiDraw=h}function TE(t){const e={geometries:0,textures:0},n={frame:0,calls:0,triangles:0,points:0,lines:0};function i(s,a,o){switch(n.calls++,a){case t.TRIANGLES:n.triangles+=o*(s/3);break;case t.LINES:n.lines+=o*(s/2);break;case t.LINE_STRIP:n.lines+=o*(s-1);break;case t.LINE_LOOP:n.lines+=o*s;break;case t.POINTS:n.points+=o*s;break;default:lt("WebGLInfo: Unknown draw mode:",a);break}}function r(){n.calls=0,n.triangles=0,n.points=0,n.lines=0}return{memory:e,render:n,programs:null,autoReset:!0,reset:r,update:i}}function AE(t,e,n){const i=new WeakMap,r=new At;function s(a,o,l){const c=a.morphTargetInfluences,h=o.morphAttributes.position||o.morphAttributes.normal||o.morphAttributes.color,f=h!==void 0?h.length:0;let u=i.get(o);if(u===void 0||u.count!==f){let L=function(){_.dispose(),i.delete(o),o.removeEventListener("dispose",L)};var p=L;u!==void 0&&u.texture.dispose();const g=o.morphAttributes.position!==void 0,S=o.morphAttributes.normal!==void 0,v=o.morphAttributes.color!==void 0,d=o.morphAttributes.position||[],x=o.morphAttributes.normal||[],y=o.morphAttributes.color||[];let M=0;g===!0&&(M=1),S===!0&&(M=2),v===!0&&(M=3);let E=o.attributes.position.count*M,b=1;E>e.maxTextureSize&&(b=Math.ceil(E/e.maxTextureSize),E=e.maxTextureSize);const C=new Float32Array(E*b*4*f),_=new Vx(C,E,b,f);_.type=fi,_.needsUpdate=!0;const R=M*4;for(let T=0;T<f;T++){const D=d[T],V=x[T],G=y[T],k=E*b*4*T;for(let Z=0;Z<D.count;Z++){const B=Z*R;g===!0&&(r.fromBufferAttribute(D,Z),C[k+B+0]=r.x,C[k+B+1]=r.y,C[k+B+2]=r.z,C[k+B+3]=0),S===!0&&(r.fromBufferAttribute(V,Z),C[k+B+4]=r.x,C[k+B+5]=r.y,C[k+B+6]=r.z,C[k+B+7]=0),v===!0&&(r.fromBufferAttribute(G,Z),C[k+B+8]=r.x,C[k+B+9]=r.y,C[k+B+10]=r.z,C[k+B+11]=G.itemSize===4?r.w:1)}}u={count:f,texture:_,size:new at(E,b)},i.set(o,u),o.addEventListener("dispose",L)}if(a.isInstancedMesh===!0&&a.morphTexture!==null)l.getUniforms().setValue(t,"morphTexture",a.morphTexture,n);else{let g=0;for(let v=0;v<c.length;v++)g+=c[v];const S=o.morphTargetsRelative?1:1-g;l.getUniforms().setValue(t,"morphTargetBaseInfluence",S),l.getUniforms().setValue(t,"morphTargetInfluences",c)}l.getUniforms().setValue(t,"morphTargetsTexture",u.texture,n),l.getUniforms().setValue(t,"morphTargetsTextureSize",u.size)}return{update:s}}function CE(t,e,n,i,r){let s=new WeakMap;function a(c){const h=r.render.frame,f=c.geometry,u=e.get(c,f);if(s.get(u)!==h&&(e.update(u),s.set(u,h)),c.isInstancedMesh&&(c.hasEventListener("dispose",l)===!1&&c.addEventListener("dispose",l),s.get(c)!==h&&(n.update(c.instanceMatrix,t.ARRAY_BUFFER),c.instanceColor!==null&&n.update(c.instanceColor,t.ARRAY_BUFFER),s.set(c,h))),c.isSkinnedMesh){const p=c.skeleton;s.get(p)!==h&&(p.update(),s.set(p,h))}return u}function o(){s=new WeakMap}function l(c){const h=c.target;h.removeEventListener("dispose",l),i.releaseStatesOfObject(h),n.remove(h.instanceMatrix),h.instanceColor!==null&&n.remove(h.instanceColor)}return{update:a,dispose:o}}const RE={[bx]:"LINEAR_TONE_MAPPING",[Tx]:"REINHARD_TONE_MAPPING",[Ax]:"CINEON_TONE_MAPPING",[Cx]:"ACES_FILMIC_TONE_MAPPING",[Nx]:"AGX_TONE_MAPPING",[Px]:"NEUTRAL_TONE_MAPPING",[Rx]:"CUSTOM_TONE_MAPPING"};function NE(t,e,n,i,r,s){const a=new xi(e,n,{type:t,depthBuffer:r,stencilBuffer:s,samples:i?4:0,depthTexture:r?new js(e,n):void 0}),o=new xi(e,n,{type:Oi,depthBuffer:!1,stencilBuffer:!1}),l=new ln;l.setAttribute("position",new Ht([-1,3,0,-1,-1,0,3,-1,0],3)),l.setAttribute("uv",new Ht([0,2,0,0,2,0],2));const c=new w1({uniforms:{tDiffuse:{value:null}},vertexShader:`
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
			}`,depthTest:!1,depthWrite:!1}),h=new zn(l,c),f=new Qx(-1,1,1,-1,0,1);let u=null,p=null,g=!1,S,v=null,d=[],x=!1;this.setSize=function(y,M){a.setSize(y,M),o.setSize(y,M);for(let E=0;E<d.length;E++){const b=d[E];b.setSize&&b.setSize(y,M)}},this.setEffects=function(y){d=y,x=d.length>0&&d[0].isRenderPass===!0;const M=a.width,E=a.height;for(let b=0;b<d.length;b++){const C=d[b];C.setSize&&C.setSize(M,E)}},this.begin=function(y,M){if(g||y.toneMapping===gi&&d.length===0)return!1;if(v=M,M!==null){const E=M.width,b=M.height;(a.width!==E||a.height!==b)&&this.setSize(E,b)}return x===!1&&y.setRenderTarget(a),S=y.toneMapping,y.toneMapping=gi,!0},this.hasRenderPass=function(){return x},this.end=function(y,M){y.toneMapping=S,g=!0;let E=a,b=o;for(let C=0;C<d.length;C++){const _=d[C];if(_.enabled!==!1&&(_.render(y,b,E,M),_.needsSwap!==!1)){const R=E;E=b,b=R}}if(u!==y.outputColorSpace||p!==y.toneMapping){u=y.outputColorSpace,p=y.toneMapping,c.defines={},st.getTransfer(u)===dt&&(c.defines.SRGB_TRANSFER="");const C=RE[p];C&&(c.defines[C]=""),c.needsUpdate=!0}c.uniforms.tDiffuse.value=E.texture,y.setRenderTarget(v),y.render(h,f),v=null,g=!1},this.isCompositing=function(){return g},this.dispose=function(){a.depthTexture&&a.depthTexture.dispose(),a.dispose(),o.dispose(),l.dispose(),c.dispose()}}const nv=new on,uf=new js(1,1),iv=new Vx,rv=new e1,sv=new qx,km=[],Fm=[],Om=new Float32Array(16),Bm=new Float32Array(9),zm=new Float32Array(4);function Js(t,e,n){const i=t[0];if(i<=0||i>0)return t;const r=e*n;let s=km[r];if(s===void 0&&(s=new Float32Array(r),km[r]=s),e!==0){i.toArray(s,0);for(let a=1,o=0;a!==e;++a)o+=n,t[a].toArray(s,o)}return s}function Ft(t,e){if(t.length!==e.length)return!1;for(let n=0,i=t.length;n<i;n++)if(t[n]!==e[n])return!1;return!0}function Ot(t,e){for(let n=0,i=e.length;n<i;n++)t[n]=e[n]}function _c(t,e){let n=Fm[e];n===void 0&&(n=new Int32Array(e),Fm[e]=n);for(let i=0;i!==e;++i)n[i]=t.allocateTextureUnit();return n}function PE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1f(this.addr,e),n[0]=e)}function LE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2f(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(Ft(n,e))return;t.uniform2fv(this.addr,e),Ot(n,e)}}function DE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3f(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else if(e.r!==void 0)(n[0]!==e.r||n[1]!==e.g||n[2]!==e.b)&&(t.uniform3f(this.addr,e.r,e.g,e.b),n[0]=e.r,n[1]=e.g,n[2]=e.b);else{if(Ft(n,e))return;t.uniform3fv(this.addr,e),Ot(n,e)}}function IE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4f(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(Ft(n,e))return;t.uniform4fv(this.addr,e),Ot(n,e)}}function UE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(Ft(n,e))return;t.uniformMatrix2fv(this.addr,!1,e),Ot(n,e)}else{if(Ft(n,i))return;zm.set(i),t.uniformMatrix2fv(this.addr,!1,zm),Ot(n,i)}}function kE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(Ft(n,e))return;t.uniformMatrix3fv(this.addr,!1,e),Ot(n,e)}else{if(Ft(n,i))return;Bm.set(i),t.uniformMatrix3fv(this.addr,!1,Bm),Ot(n,i)}}function FE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(Ft(n,e))return;t.uniformMatrix4fv(this.addr,!1,e),Ot(n,e)}else{if(Ft(n,i))return;Om.set(i),t.uniformMatrix4fv(this.addr,!1,Om),Ot(n,i)}}function OE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1i(this.addr,e),n[0]=e)}function BE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2i(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(Ft(n,e))return;t.uniform2iv(this.addr,e),Ot(n,e)}}function zE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3i(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else{if(Ft(n,e))return;t.uniform3iv(this.addr,e),Ot(n,e)}}function VE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4i(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(Ft(n,e))return;t.uniform4iv(this.addr,e),Ot(n,e)}}function HE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1ui(this.addr,e),n[0]=e)}function GE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2ui(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(Ft(n,e))return;t.uniform2uiv(this.addr,e),Ot(n,e)}}function WE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3ui(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else{if(Ft(n,e))return;t.uniform3uiv(this.addr,e),Ot(n,e)}}function jE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4ui(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(Ft(n,e))return;t.uniform4uiv(this.addr,e),Ot(n,e)}}function XE(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r);let s;this.type===t.SAMPLER_2D_SHADOW?(uf.compareFunction=n.isReversedDepthBuffer()?xh:gh,s=uf):s=nv,n.setTexture2D(e||s,r)}function $E(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r),n.setTexture3D(e||rv,r)}function qE(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r),n.setTextureCube(e||sv,r)}function YE(t,e,n){const i=this.cache,r=n.allocateTextureUnit();i[0]!==r&&(t.uniform1i(this.addr,r),i[0]=r),n.setTexture2DArray(e||iv,r)}function KE(t){switch(t){case 5126:return PE;case 35664:return LE;case 35665:return DE;case 35666:return IE;case 35674:return UE;case 35675:return kE;case 35676:return FE;case 5124:case 35670:return OE;case 35667:case 35671:return BE;case 35668:case 35672:return zE;case 35669:case 35673:return VE;case 5125:return HE;case 36294:return GE;case 36295:return WE;case 36296:return jE;case 35678:case 36198:case 36298:case 36306:case 35682:return XE;case 35679:case 36299:case 36307:return $E;case 35680:case 36300:case 36308:case 36293:return qE;case 36289:case 36303:case 36311:case 36292:return YE}}function ZE(t,e){t.uniform1fv(this.addr,e)}function QE(t,e){const n=Js(e,this.size,2);t.uniform2fv(this.addr,n)}function JE(t,e){const n=Js(e,this.size,3);t.uniform3fv(this.addr,n)}function eb(t,e){const n=Js(e,this.size,4);t.uniform4fv(this.addr,n)}function tb(t,e){const n=Js(e,this.size,4);t.uniformMatrix2fv(this.addr,!1,n)}function nb(t,e){const n=Js(e,this.size,9);t.uniformMatrix3fv(this.addr,!1,n)}function ib(t,e){const n=Js(e,this.size,16);t.uniformMatrix4fv(this.addr,!1,n)}function rb(t,e){t.uniform1iv(this.addr,e)}function sb(t,e){t.uniform2iv(this.addr,e)}function ab(t,e){t.uniform3iv(this.addr,e)}function ob(t,e){t.uniform4iv(this.addr,e)}function lb(t,e){t.uniform1uiv(this.addr,e)}function cb(t,e){t.uniform2uiv(this.addr,e)}function ub(t,e){t.uniform3uiv(this.addr,e)}function db(t,e){t.uniform4uiv(this.addr,e)}function fb(t,e,n){const i=this.cache,r=e.length,s=_c(n,r);Ft(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));let a;this.type===t.SAMPLER_2D_SHADOW?a=uf:a=nv;for(let o=0;o!==r;++o)n.setTexture2D(e[o]||a,s[o])}function hb(t,e,n){const i=this.cache,r=e.length,s=_c(n,r);Ft(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));for(let a=0;a!==r;++a)n.setTexture3D(e[a]||rv,s[a])}function pb(t,e,n){const i=this.cache,r=e.length,s=_c(n,r);Ft(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));for(let a=0;a!==r;++a)n.setTextureCube(e[a]||sv,s[a])}function mb(t,e,n){const i=this.cache,r=e.length,s=_c(n,r);Ft(i,s)||(t.uniform1iv(this.addr,s),Ot(i,s));for(let a=0;a!==r;++a)n.setTexture2DArray(e[a]||iv,s[a])}function gb(t){switch(t){case 5126:return ZE;case 35664:return QE;case 35665:return JE;case 35666:return eb;case 35674:return tb;case 35675:return nb;case 35676:return ib;case 5124:case 35670:return rb;case 35667:case 35671:return sb;case 35668:case 35672:return ab;case 35669:case 35673:return ob;case 5125:return lb;case 36294:return cb;case 36295:return ub;case 36296:return db;case 35678:case 36198:case 36298:case 36306:case 35682:return fb;case 35679:case 36299:case 36307:return hb;case 35680:case 36300:case 36308:case 36293:return pb;case 36289:case 36303:case 36311:case 36292:return mb}}class xb{constructor(e,n,i){this.id=e,this.addr=i,this.cache=[],this.type=n.type,this.setValue=KE(n.type)}}class vb{constructor(e,n,i){this.id=e,this.addr=i,this.cache=[],this.type=n.type,this.size=n.size,this.setValue=gb(n.type)}}class _b{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,n,i){const r=this.seq;for(let s=0,a=r.length;s!==a;++s){const o=r[s];o.setValue(e,n[o.id],i)}}}const Eu=/(\w+)(\])?(\[|\.)?/g;function Vm(t,e){t.seq.push(e),t.map[e.id]=e}function yb(t,e,n){const i=t.name,r=i.length;for(Eu.lastIndex=0;;){const s=Eu.exec(i),a=Eu.lastIndex;let o=s[1];const l=s[2]==="]",c=s[3];if(l&&(o=o|0),c===void 0||c==="["&&a+2===r){Vm(n,c===void 0?new xb(o,t,e):new vb(o,t,e));break}else{let f=n.map[o];f===void 0&&(f=new _b(o),Vm(n,f)),n=f}}}class _l{constructor(e,n){this.seq=[],this.map={};const i=e.getProgramParameter(n,e.ACTIVE_UNIFORMS);for(let a=0;a<i;++a){const o=e.getActiveUniform(n,a),l=e.getUniformLocation(n,o.name);yb(o,l,this)}const r=[],s=[];for(const a of this.seq)a.type===e.SAMPLER_2D_SHADOW||a.type===e.SAMPLER_CUBE_SHADOW||a.type===e.SAMPLER_2D_ARRAY_SHADOW?r.push(a):s.push(a);r.length>0&&(this.seq=r.concat(s))}setValue(e,n,i,r){const s=this.map[n];s!==void 0&&s.setValue(e,i,r)}setOptional(e,n,i){const r=n[i];r!==void 0&&this.setValue(e,i,r)}static upload(e,n,i,r){for(let s=0,a=n.length;s!==a;++s){const o=n[s],l=i[o.id];l.needsUpdate!==!1&&o.setValue(e,l.value,r)}}static seqWithValue(e,n){const i=[];for(let r=0,s=e.length;r!==s;++r){const a=e[r];a.id in n&&i.push(a)}return i}}function Hm(t,e,n){const i=t.createShader(e);return t.shaderSource(i,n),t.compileShader(i),i}const Sb=37297;let Mb=0;function wb(t,e){const n=t.split(`
`),i=[],r=Math.max(e-6,0),s=Math.min(e+6,n.length);for(let a=r;a<s;a++){const o=a+1;i.push(`${o===e?">":" "} ${o}: ${n[a]}`)}return i.join(`
`)}const Gm=new $e;function Eb(t){st._getMatrix(Gm,st.workingColorSpace,t);const e=`mat3( ${Gm.elements.map(n=>n.toFixed(4))} )`;switch(st.getTransfer(t)){case ql:return[e,"LinearTransferOETF"];case dt:return[e,"sRGBTransferOETF"];default:return We("WebGLProgram: Unsupported color space: ",t),[e,"LinearTransferOETF"]}}function Wm(t,e,n){const i=t.getShaderParameter(e,t.COMPILE_STATUS),s=(t.getShaderInfoLog(e)||"").trim();if(i&&s==="")return"";const a=/ERROR: 0:(\d+)/.exec(s);if(a){const o=parseInt(a[1]);return n.toUpperCase()+`

`+s+`

`+wb(t.getShaderSource(e),o)}else return s}function bb(t,e){const n=Eb(e);return[`vec4 ${t}( vec4 value ) {`,`	return ${n[1]}( vec4( value.rgb * ${n[0]}, value.a ) );`,"}"].join(`
`)}const Tb={[bx]:"Linear",[Tx]:"Reinhard",[Ax]:"Cineon",[Cx]:"ACESFilmic",[Nx]:"AgX",[Px]:"Neutral",[Rx]:"Custom"};function Ab(t,e){const n=Tb[e];return n===void 0?(We("WebGLProgram: Unsupported toneMapping:",e),"vec3 "+t+"( vec3 color ) { return LinearToneMapping( color ); }"):"vec3 "+t+"( vec3 color ) { return "+n+"ToneMapping( color ); }"}const el=new z;function Cb(){st.getLuminanceCoefficients(el);const t=el.x.toFixed(4),e=el.y.toFixed(4),n=el.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${t}, ${e}, ${n} );`,"	return dot( weights, rgb );","}"].join(`
`)}function Rb(t){return[t.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",t.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Sa).join(`
`)}function Nb(t){const e=[];for(const n in t){const i=t[n];i!==!1&&e.push("#define "+n+" "+i)}return e.join(`
`)}function Pb(t,e){const n={},i=t.getProgramParameter(e,t.ACTIVE_ATTRIBUTES);for(let r=0;r<i;r++){const s=t.getActiveAttrib(e,r),a=s.name;let o=1;s.type===t.FLOAT_MAT2&&(o=2),s.type===t.FLOAT_MAT3&&(o=3),s.type===t.FLOAT_MAT4&&(o=4),n[a]={type:s.type,location:t.getAttribLocation(e,a),locationSize:o}}return n}function Sa(t){return t!==""}function jm(t,e){const n=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return t.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,n).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function Xm(t,e){return t.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}const Lb=/^[ \t]*#include +<([\w\d./]+)>/gm;function df(t){return t.replace(Lb,Ib)}const Db=new Map;function Ib(t,e){let n=Ze[e];if(n===void 0){const i=Db.get(e);if(i!==void 0)n=Ze[i],We('WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,i);else throw new Error("THREE.WebGLProgram: Can not resolve #include <"+e+">")}return df(n)}const Ub=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function $m(t){return t.replace(Ub,kb)}function kb(t,e,n,i){let r="";for(let s=parseInt(e);s<parseInt(n);s++)r+=i.replace(/\[\s*i\s*\]/g,"[ "+s+" ]").replace(/UNROLLED_LOOP_INDEX/g,s);return r}function qm(t){let e=`precision ${t.precision} float;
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
#define LOW_PRECISION`),e}const Fb={[pl]:"SHADOWMAP_TYPE_PCF",[ya]:"SHADOWMAP_TYPE_VSM"};function Ob(t){return Fb[t.shadowMapType]||"SHADOWMAP_TYPE_BASIC"}const Bb={[Gr]:"ENVMAP_TYPE_CUBE",[Ws]:"ENVMAP_TYPE_CUBE",[mc]:"ENVMAP_TYPE_CUBE_UV"};function zb(t){return t.envMap===!1?"ENVMAP_TYPE_CUBE":Bb[t.envMapMode]||"ENVMAP_TYPE_CUBE"}const Vb={[Ws]:"ENVMAP_MODE_REFRACTION"};function Hb(t){return t.envMap===!1?"ENVMAP_MODE_REFLECTION":Vb[t.envMapMode]||"ENVMAP_MODE_REFLECTION"}const Gb={[Ex]:"ENVMAP_BLENDING_MULTIPLY",[vS]:"ENVMAP_BLENDING_MIX",[_S]:"ENVMAP_BLENDING_ADD"};function Wb(t){return t.envMap===!1?"ENVMAP_BLENDING_NONE":Gb[t.combine]||"ENVMAP_BLENDING_NONE"}function jb(t){const e=t.envMapCubeUVHeight;if(e===null)return null;const n=Math.log2(e)-2,i=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,n),7*16)),texelHeight:i,maxMip:n}}function Xb(t,e,n,i){const r=t.getContext(),s=n.defines;let a=n.vertexShader,o=n.fragmentShader;const l=Ob(n),c=zb(n),h=Hb(n),f=Wb(n),u=jb(n),p=Rb(n),g=Nb(s),S=r.createProgram();let v,d,x=n.glslVersion?"#version "+n.glslVersion+`
`:"";n.isRawShaderMaterial?(v=["#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g].filter(Sa).join(`
`),v.length>0&&(v+=`
`),d=["#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g].filter(Sa).join(`
`),d.length>0&&(d+=`
`)):(v=[qm(n),"#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g,n.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",n.batching?"#define USE_BATCHING":"",n.batchingColor?"#define USE_BATCHING_COLOR":"",n.instancing?"#define USE_INSTANCING":"",n.instancingColor?"#define USE_INSTANCING_COLOR":"",n.instancingMorph?"#define USE_INSTANCING_MORPH":"",n.useFog&&n.fog?"#define USE_FOG":"",n.useFog&&n.fogExp2?"#define FOG_EXP2":"",n.map?"#define USE_MAP":"",n.envMap?"#define USE_ENVMAP":"",n.envMap?"#define "+h:"",n.lightMap?"#define USE_LIGHTMAP":"",n.aoMap?"#define USE_AOMAP":"",n.bumpMap?"#define USE_BUMPMAP":"",n.normalMap?"#define USE_NORMALMAP":"",n.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",n.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",n.displacementMap?"#define USE_DISPLACEMENTMAP":"",n.emissiveMap?"#define USE_EMISSIVEMAP":"",n.anisotropy?"#define USE_ANISOTROPY":"",n.anisotropyMap?"#define USE_ANISOTROPYMAP":"",n.clearcoatMap?"#define USE_CLEARCOATMAP":"",n.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",n.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",n.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",n.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",n.specularMap?"#define USE_SPECULARMAP":"",n.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",n.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",n.roughnessMap?"#define USE_ROUGHNESSMAP":"",n.metalnessMap?"#define USE_METALNESSMAP":"",n.alphaMap?"#define USE_ALPHAMAP":"",n.alphaHash?"#define USE_ALPHAHASH":"",n.transmission?"#define USE_TRANSMISSION":"",n.transmissionMap?"#define USE_TRANSMISSIONMAP":"",n.thicknessMap?"#define USE_THICKNESSMAP":"",n.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",n.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",n.mapUv?"#define MAP_UV "+n.mapUv:"",n.alphaMapUv?"#define ALPHAMAP_UV "+n.alphaMapUv:"",n.lightMapUv?"#define LIGHTMAP_UV "+n.lightMapUv:"",n.aoMapUv?"#define AOMAP_UV "+n.aoMapUv:"",n.emissiveMapUv?"#define EMISSIVEMAP_UV "+n.emissiveMapUv:"",n.bumpMapUv?"#define BUMPMAP_UV "+n.bumpMapUv:"",n.normalMapUv?"#define NORMALMAP_UV "+n.normalMapUv:"",n.displacementMapUv?"#define DISPLACEMENTMAP_UV "+n.displacementMapUv:"",n.metalnessMapUv?"#define METALNESSMAP_UV "+n.metalnessMapUv:"",n.roughnessMapUv?"#define ROUGHNESSMAP_UV "+n.roughnessMapUv:"",n.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+n.anisotropyMapUv:"",n.clearcoatMapUv?"#define CLEARCOATMAP_UV "+n.clearcoatMapUv:"",n.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+n.clearcoatNormalMapUv:"",n.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+n.clearcoatRoughnessMapUv:"",n.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+n.iridescenceMapUv:"",n.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+n.iridescenceThicknessMapUv:"",n.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+n.sheenColorMapUv:"",n.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+n.sheenRoughnessMapUv:"",n.specularMapUv?"#define SPECULARMAP_UV "+n.specularMapUv:"",n.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+n.specularColorMapUv:"",n.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+n.specularIntensityMapUv:"",n.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+n.transmissionMapUv:"",n.thicknessMapUv?"#define THICKNESSMAP_UV "+n.thicknessMapUv:"",n.vertexTangents&&n.flatShading===!1?"#define USE_TANGENT":"",n.vertexNormals?"#define HAS_NORMAL":"",n.vertexColors?"#define USE_COLOR":"",n.vertexAlphas?"#define USE_COLOR_ALPHA":"",n.vertexUv1s?"#define USE_UV1":"",n.vertexUv2s?"#define USE_UV2":"",n.vertexUv3s?"#define USE_UV3":"",n.pointsUvs?"#define USE_POINTS_UV":"",n.flatShading?"#define FLAT_SHADED":"",n.skinning?"#define USE_SKINNING":"",n.morphTargets?"#define USE_MORPHTARGETS":"",n.morphNormals&&n.flatShading===!1?"#define USE_MORPHNORMALS":"",n.morphColors?"#define USE_MORPHCOLORS":"",n.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+n.morphTextureStride:"",n.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+n.morphTargetsCount:"",n.doubleSided?"#define DOUBLE_SIDED":"",n.flipSided?"#define FLIP_SIDED":"",n.shadowMapEnabled?"#define USE_SHADOWMAP":"",n.shadowMapEnabled?"#define "+l:"",n.sizeAttenuation?"#define USE_SIZEATTENUATION":"",n.numLightProbes>0?"#define USE_LIGHT_PROBES":"",n.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",n.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(Sa).join(`
`),d=[qm(n),"#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g,n.useFog&&n.fog?"#define USE_FOG":"",n.useFog&&n.fogExp2?"#define FOG_EXP2":"",n.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",n.map?"#define USE_MAP":"",n.matcap?"#define USE_MATCAP":"",n.envMap?"#define USE_ENVMAP":"",n.envMap?"#define "+c:"",n.envMap?"#define "+h:"",n.envMap?"#define "+f:"",u?"#define CUBEUV_TEXEL_WIDTH "+u.texelWidth:"",u?"#define CUBEUV_TEXEL_HEIGHT "+u.texelHeight:"",u?"#define CUBEUV_MAX_MIP "+u.maxMip+".0":"",n.lightMap?"#define USE_LIGHTMAP":"",n.aoMap?"#define USE_AOMAP":"",n.bumpMap?"#define USE_BUMPMAP":"",n.normalMap?"#define USE_NORMALMAP":"",n.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",n.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",n.packedNormalMap?"#define USE_PACKED_NORMALMAP":"",n.emissiveMap?"#define USE_EMISSIVEMAP":"",n.anisotropy?"#define USE_ANISOTROPY":"",n.anisotropyMap?"#define USE_ANISOTROPYMAP":"",n.clearcoat?"#define USE_CLEARCOAT":"",n.clearcoatMap?"#define USE_CLEARCOATMAP":"",n.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",n.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",n.dispersion?"#define USE_DISPERSION":"",n.iridescence?"#define USE_IRIDESCENCE":"",n.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",n.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",n.specularMap?"#define USE_SPECULARMAP":"",n.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",n.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",n.roughnessMap?"#define USE_ROUGHNESSMAP":"",n.metalnessMap?"#define USE_METALNESSMAP":"",n.alphaMap?"#define USE_ALPHAMAP":"",n.alphaTest?"#define USE_ALPHATEST":"",n.alphaHash?"#define USE_ALPHAHASH":"",n.sheen?"#define USE_SHEEN":"",n.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",n.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",n.transmission?"#define USE_TRANSMISSION":"",n.transmissionMap?"#define USE_TRANSMISSIONMAP":"",n.thicknessMap?"#define USE_THICKNESSMAP":"",n.vertexTangents&&n.flatShading===!1?"#define USE_TANGENT":"",n.vertexColors||n.instancingColor?"#define USE_COLOR":"",n.vertexAlphas||n.batchingColor?"#define USE_COLOR_ALPHA":"",n.vertexUv1s?"#define USE_UV1":"",n.vertexUv2s?"#define USE_UV2":"",n.vertexUv3s?"#define USE_UV3":"",n.pointsUvs?"#define USE_POINTS_UV":"",n.gradientMap?"#define USE_GRADIENTMAP":"",n.flatShading?"#define FLAT_SHADED":"",n.doubleSided?"#define DOUBLE_SIDED":"",n.flipSided?"#define FLIP_SIDED":"",n.shadowMapEnabled?"#define USE_SHADOWMAP":"",n.shadowMapEnabled?"#define "+l:"",n.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",n.numLightProbes>0?"#define USE_LIGHT_PROBES":"",n.numLightProbeGrids>0?"#define USE_LIGHT_PROBES_GRID":"",n.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",n.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",n.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",n.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",n.toneMapping!==gi?"#define TONE_MAPPING":"",n.toneMapping!==gi?Ze.tonemapping_pars_fragment:"",n.toneMapping!==gi?Ab("toneMapping",n.toneMapping):"",n.dithering?"#define DITHERING":"",n.opaque?"#define OPAQUE":"",Ze.colorspace_pars_fragment,bb("linearToOutputTexel",n.outputColorSpace),Cb(),n.useDepthPacking?"#define DEPTH_PACKING "+n.depthPacking:"",`
`].filter(Sa).join(`
`)),a=df(a),a=jm(a,n),a=Xm(a,n),o=df(o),o=jm(o,n),o=Xm(o,n),a=$m(a),o=$m(o),n.isRawShaderMaterial!==!0&&(x=`#version 300 es
`,v=[p,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+v,d=["#define varying in",n.glslVersion===rm?"":"layout(location = 0) out highp vec4 pc_fragColor;",n.glslVersion===rm?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+d);const y=x+v+a,M=x+d+o,E=Hm(r,r.VERTEX_SHADER,y),b=Hm(r,r.FRAGMENT_SHADER,M);r.attachShader(S,E),r.attachShader(S,b),n.index0AttributeName!==void 0?r.bindAttribLocation(S,0,n.index0AttributeName):n.hasPositionAttribute===!0&&r.bindAttribLocation(S,0,"position"),r.linkProgram(S);function C(T){if(t.debug.checkShaderErrors){const D=r.getProgramInfoLog(S)||"",V=r.getShaderInfoLog(E)||"",G=r.getShaderInfoLog(b)||"",k=D.trim(),Z=V.trim(),B=G.trim();let U=!0,q=!0;if(r.getProgramParameter(S,r.LINK_STATUS)===!1)if(U=!1,typeof t.debug.onShaderError=="function")t.debug.onShaderError(r,S,E,b);else{const ne=Wm(r,E,"vertex"),ce=Wm(r,b,"fragment");lt("WebGLProgram: Shader Error "+r.getError()+" - VALIDATE_STATUS "+r.getProgramParameter(S,r.VALIDATE_STATUS)+`

Material Name: `+T.name+`
Material Type: `+T.type+`

Program Info Log: `+k+`
`+ne+`
`+ce)}else k!==""?We("WebGLProgram: Program Info Log:",k):(Z===""||B==="")&&(q=!1);q&&(T.diagnostics={runnable:U,programLog:k,vertexShader:{log:Z,prefix:v},fragmentShader:{log:B,prefix:d}})}r.deleteShader(E),r.deleteShader(b),_=new _l(r,S),R=Pb(r,S)}let _;this.getUniforms=function(){return _===void 0&&C(this),_};let R;this.getAttributes=function(){return R===void 0&&C(this),R};let L=n.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return L===!1&&(L=r.getProgramParameter(S,Sb)),L},this.destroy=function(){i.releaseStatesOfProgram(this),r.deleteProgram(S),this.program=void 0},this.type=n.shaderType,this.name=n.shaderName,this.id=Mb++,this.cacheKey=e,this.usedTimes=1,this.program=S,this.vertexShader=E,this.fragmentShader=b,this}let $b=0;class qb{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e,n,i){const r=this._getShaderCacheForMaterial(e);return r.has(n)===!1&&(r.add(n),n.usedTimes++),r.has(i)===!1&&(r.add(i),i.usedTimes++),this}remove(e){const n=this.materialCache.get(e);for(const i of n)i.usedTimes--,i.usedTimes===0&&this.shaderCache.delete(i.code);return this.materialCache.delete(e),this}getVertexShaderStage(e){return this._getShaderStage(e.vertexShader)}getFragmentShaderStage(e){return this._getShaderStage(e.fragmentShader)}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){const n=this.materialCache;let i=n.get(e);return i===void 0&&(i=new Set,n.set(e,i)),i}_getShaderStage(e){const n=this.shaderCache;let i=n.get(e);return i===void 0&&(i=new Yb(e),n.set(e,i)),i}}class Yb{constructor(e){this.id=$b++,this.code=e,this.usedTimes=0}}function Kb(t){return t===Wr||t===jl||t===Xl}function Zb(t,e,n,i,r,s){const a=new Hx,o=new qb,l=new Set,c=[],h=new Map,f=i.logarithmicDepthBuffer;let u=i.precision;const p={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distance",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function g(_){return l.add(_),_===0?"uv":`uv${_}`}function S(_,R,L,T,D,V){const G=T.fog,k=D.geometry,Z=_.isMeshStandardMaterial||_.isMeshLambertMaterial||_.isMeshPhongMaterial?T.environment:null,B=_.isMeshStandardMaterial||_.isMeshLambertMaterial&&!_.envMap||_.isMeshPhongMaterial&&!_.envMap,U=e.get(_.envMap||Z,B),q=U&&U.mapping===mc?U.image.height:null,ne=p[_.type];_.precision!==null&&(u=i.getMaxPrecision(_.precision),u!==_.precision&&We("WebGLProgram.getParameters:",_.precision,"not supported, using",u,"instead."));const ce=k.morphAttributes.position||k.morphAttributes.normal||k.morphAttributes.color,ue=ce!==void 0?ce.length:0;let Le=0;k.morphAttributes.position!==void 0&&(Le=1),k.morphAttributes.normal!==void 0&&(Le=2),k.morphAttributes.color!==void 0&&(Le=3);let Ye,Be,Q,se;if(ne){const Te=ci[ne];Ye=Te.vertexShader,Be=Te.fragmentShader}else{Ye=_.vertexShader,Be=_.fragmentShader;const Te=o.getVertexShaderStage(_),ut=o.getFragmentShaderStage(_);o.update(_,Te,ut),Q=Te.id,se=ut.id}const ae=t.getRenderTarget(),fe=t.state.buffers.depth.getReversed(),Ae=D.isInstancedMesh===!0,ge=D.isBatchedMesh===!0,qe=!!_.map,Ve=!!_.matcap,Xe=!!U,K=!!_.aoMap,me=!!_.lightMap,he=!!_.bumpMap&&_.wireframe===!1,je=!!_.normalMap,Ee=!!_.displacementMap,Ce=!!_.emissiveMap,ze=!!_.metalnessMap,it=!!_.roughnessMap,I=_.anisotropy>0,It=_.clearcoat>0,rt=_.dispersion>0,N=_.iridescence>0,w=_.sheen>0,O=_.transmission>0,H=I&&!!_.anisotropyMap,ee=It&&!!_.clearcoatMap,pe=It&&!!_.clearcoatNormalMap,xe=It&&!!_.clearcoatRoughnessMap,te=N&&!!_.iridescenceMap,re=N&&!!_.iridescenceThicknessMap,ve=w&&!!_.sheenColorMap,Ie=w&&!!_.sheenRoughnessMap,ye=!!_.specularMap,_e=!!_.specularColorMap,Fe=!!_.specularIntensityMap,He=O&&!!_.transmissionMap,ie=O&&!!_.thicknessMap,P=!!_.gradientMap,J=!!_.alphaMap,$=_.alphaTest>0,oe=!!_.alphaHash,Se=!!_.extensions;let le=gi;_.toneMapped&&(ae===null||ae.isXRRenderTarget===!0)&&(le=t.toneMapping);const De={shaderID:ne,shaderType:_.type,shaderName:_.name,vertexShader:Ye,fragmentShader:Be,defines:_.defines,customVertexShaderID:Q,customFragmentShaderID:se,isRawShaderMaterial:_.isRawShaderMaterial===!0,glslVersion:_.glslVersion,precision:u,batching:ge,batchingColor:ge&&D._colorsTexture!==null,instancing:Ae,instancingColor:Ae&&D.instanceColor!==null,instancingMorph:Ae&&D.morphTexture!==null,outputColorSpace:ae===null?t.outputColorSpace:ae.isXRRenderTarget===!0?ae.texture.colorSpace:st.workingColorSpace,alphaToCoverage:!!_.alphaToCoverage,map:qe,matcap:Ve,envMap:Xe,envMapMode:Xe&&U.mapping,envMapCubeUVHeight:q,aoMap:K,lightMap:me,bumpMap:he,normalMap:je,displacementMap:Ee,emissiveMap:Ce,normalMapObjectSpace:je&&_.normalMapType===MS,normalMapTangentSpace:je&&_.normalMapType===tm,packedNormalMap:je&&_.normalMapType===tm&&Kb(_.normalMap.format),metalnessMap:ze,roughnessMap:it,anisotropy:I,anisotropyMap:H,clearcoat:It,clearcoatMap:ee,clearcoatNormalMap:pe,clearcoatRoughnessMap:xe,dispersion:rt,iridescence:N,iridescenceMap:te,iridescenceThicknessMap:re,sheen:w,sheenColorMap:ve,sheenRoughnessMap:Ie,specularMap:ye,specularColorMap:_e,specularIntensityMap:Fe,transmission:O,transmissionMap:He,thicknessMap:ie,gradientMap:P,opaque:_.transparent===!1&&_.blending===Ds&&_.alphaToCoverage===!1,alphaMap:J,alphaTest:$,alphaHash:oe,combine:_.combine,mapUv:qe&&g(_.map.channel),aoMapUv:K&&g(_.aoMap.channel),lightMapUv:me&&g(_.lightMap.channel),bumpMapUv:he&&g(_.bumpMap.channel),normalMapUv:je&&g(_.normalMap.channel),displacementMapUv:Ee&&g(_.displacementMap.channel),emissiveMapUv:Ce&&g(_.emissiveMap.channel),metalnessMapUv:ze&&g(_.metalnessMap.channel),roughnessMapUv:it&&g(_.roughnessMap.channel),anisotropyMapUv:H&&g(_.anisotropyMap.channel),clearcoatMapUv:ee&&g(_.clearcoatMap.channel),clearcoatNormalMapUv:pe&&g(_.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:xe&&g(_.clearcoatRoughnessMap.channel),iridescenceMapUv:te&&g(_.iridescenceMap.channel),iridescenceThicknessMapUv:re&&g(_.iridescenceThicknessMap.channel),sheenColorMapUv:ve&&g(_.sheenColorMap.channel),sheenRoughnessMapUv:Ie&&g(_.sheenRoughnessMap.channel),specularMapUv:ye&&g(_.specularMap.channel),specularColorMapUv:_e&&g(_.specularColorMap.channel),specularIntensityMapUv:Fe&&g(_.specularIntensityMap.channel),transmissionMapUv:He&&g(_.transmissionMap.channel),thicknessMapUv:ie&&g(_.thicknessMap.channel),alphaMapUv:J&&g(_.alphaMap.channel),vertexTangents:!!k.attributes.tangent&&(je||I),vertexNormals:!!k.attributes.normal,vertexColors:_.vertexColors,vertexAlphas:_.vertexColors===!0&&!!k.attributes.color&&k.attributes.color.itemSize===4,pointsUvs:D.isPoints===!0&&!!k.attributes.uv&&(qe||J),fog:!!G,useFog:_.fog===!0,fogExp2:!!G&&G.isFogExp2,flatShading:_.wireframe===!1&&(_.flatShading===!0||k.attributes.normal===void 0&&je===!1&&(_.isMeshLambertMaterial||_.isMeshPhongMaterial||_.isMeshStandardMaterial||_.isMeshPhysicalMaterial)),sizeAttenuation:_.sizeAttenuation===!0,logarithmicDepthBuffer:f,reversedDepthBuffer:fe,skinning:D.isSkinnedMesh===!0,hasPositionAttribute:k.attributes.position!==void 0,morphTargets:k.morphAttributes.position!==void 0,morphNormals:k.morphAttributes.normal!==void 0,morphColors:k.morphAttributes.color!==void 0,morphTargetsCount:ue,morphTextureStride:Le,numDirLights:R.directional.length,numPointLights:R.point.length,numSpotLights:R.spot.length,numSpotLightMaps:R.spotLightMap.length,numRectAreaLights:R.rectArea.length,numHemiLights:R.hemi.length,numDirLightShadows:R.directionalShadowMap.length,numPointLightShadows:R.pointShadowMap.length,numSpotLightShadows:R.spotShadowMap.length,numSpotLightShadowsWithMaps:R.numSpotLightShadowsWithMaps,numLightProbes:R.numLightProbes,numLightProbeGrids:V.length,numClippingPlanes:s.numPlanes,numClipIntersection:s.numIntersection,dithering:_.dithering,shadowMapEnabled:t.shadowMap.enabled&&L.length>0,shadowMapType:t.shadowMap.type,toneMapping:le,decodeVideoTexture:qe&&_.map.isVideoTexture===!0&&st.getTransfer(_.map.colorSpace)===dt,decodeVideoTextureEmissive:Ce&&_.emissiveMap.isVideoTexture===!0&&st.getTransfer(_.emissiveMap.colorSpace)===dt,premultipliedAlpha:_.premultipliedAlpha,doubleSided:_.side===di,flipSided:_.side===gn,useDepthPacking:_.depthPacking>=0,depthPacking:_.depthPacking||0,index0AttributeName:_.index0AttributeName,extensionClipCullDistance:Se&&_.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(Se&&_.extensions.multiDraw===!0||ge)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:_.customProgramCacheKey()};return De.vertexUv1s=l.has(1),De.vertexUv2s=l.has(2),De.vertexUv3s=l.has(3),l.clear(),De}function v(_){const R=[];if(_.shaderID?R.push(_.shaderID):(R.push(_.customVertexShaderID),R.push(_.customFragmentShaderID)),_.defines!==void 0)for(const L in _.defines)R.push(L),R.push(_.defines[L]);return _.isRawShaderMaterial===!1&&(d(R,_),x(R,_),R.push(t.outputColorSpace)),R.push(_.customProgramCacheKey),R.join()}function d(_,R){_.push(R.precision),_.push(R.outputColorSpace),_.push(R.envMapMode),_.push(R.envMapCubeUVHeight),_.push(R.mapUv),_.push(R.alphaMapUv),_.push(R.lightMapUv),_.push(R.aoMapUv),_.push(R.bumpMapUv),_.push(R.normalMapUv),_.push(R.displacementMapUv),_.push(R.emissiveMapUv),_.push(R.metalnessMapUv),_.push(R.roughnessMapUv),_.push(R.anisotropyMapUv),_.push(R.clearcoatMapUv),_.push(R.clearcoatNormalMapUv),_.push(R.clearcoatRoughnessMapUv),_.push(R.iridescenceMapUv),_.push(R.iridescenceThicknessMapUv),_.push(R.sheenColorMapUv),_.push(R.sheenRoughnessMapUv),_.push(R.specularMapUv),_.push(R.specularColorMapUv),_.push(R.specularIntensityMapUv),_.push(R.transmissionMapUv),_.push(R.thicknessMapUv),_.push(R.combine),_.push(R.fogExp2),_.push(R.sizeAttenuation),_.push(R.morphTargetsCount),_.push(R.morphAttributeCount),_.push(R.numDirLights),_.push(R.numPointLights),_.push(R.numSpotLights),_.push(R.numSpotLightMaps),_.push(R.numHemiLights),_.push(R.numRectAreaLights),_.push(R.numDirLightShadows),_.push(R.numPointLightShadows),_.push(R.numSpotLightShadows),_.push(R.numSpotLightShadowsWithMaps),_.push(R.numLightProbes),_.push(R.shadowMapType),_.push(R.toneMapping),_.push(R.numClippingPlanes),_.push(R.numClipIntersection),_.push(R.depthPacking)}function x(_,R){a.disableAll(),R.instancing&&a.enable(0),R.instancingColor&&a.enable(1),R.instancingMorph&&a.enable(2),R.matcap&&a.enable(3),R.envMap&&a.enable(4),R.normalMapObjectSpace&&a.enable(5),R.normalMapTangentSpace&&a.enable(6),R.clearcoat&&a.enable(7),R.iridescence&&a.enable(8),R.alphaTest&&a.enable(9),R.vertexColors&&a.enable(10),R.vertexAlphas&&a.enable(11),R.vertexUv1s&&a.enable(12),R.vertexUv2s&&a.enable(13),R.vertexUv3s&&a.enable(14),R.vertexTangents&&a.enable(15),R.anisotropy&&a.enable(16),R.alphaHash&&a.enable(17),R.batching&&a.enable(18),R.dispersion&&a.enable(19),R.batchingColor&&a.enable(20),R.gradientMap&&a.enable(21),R.packedNormalMap&&a.enable(22),R.vertexNormals&&a.enable(23),_.push(a.mask),a.disableAll(),R.fog&&a.enable(0),R.useFog&&a.enable(1),R.flatShading&&a.enable(2),R.logarithmicDepthBuffer&&a.enable(3),R.reversedDepthBuffer&&a.enable(4),R.skinning&&a.enable(5),R.morphTargets&&a.enable(6),R.morphNormals&&a.enable(7),R.morphColors&&a.enable(8),R.premultipliedAlpha&&a.enable(9),R.shadowMapEnabled&&a.enable(10),R.doubleSided&&a.enable(11),R.flipSided&&a.enable(12),R.useDepthPacking&&a.enable(13),R.dithering&&a.enable(14),R.transmission&&a.enable(15),R.sheen&&a.enable(16),R.opaque&&a.enable(17),R.pointsUvs&&a.enable(18),R.decodeVideoTexture&&a.enable(19),R.decodeVideoTextureEmissive&&a.enable(20),R.alphaToCoverage&&a.enable(21),R.numLightProbeGrids>0&&a.enable(22),R.hasPositionAttribute&&a.enable(23),_.push(a.mask)}function y(_){const R=p[_.type];let L;if(R){const T=ci[R];L=y1.clone(T.uniforms)}else L=_.uniforms;return L}function M(_,R){let L=h.get(R);return L!==void 0?++L.usedTimes:(L=new Xb(t,R,_,r),c.push(L),h.set(R,L)),L}function E(_){if(--_.usedTimes===0){const R=c.indexOf(_);c[R]=c[c.length-1],c.pop(),h.delete(_.cacheKey),_.destroy()}}function b(_){o.remove(_)}function C(){o.dispose()}return{getParameters:S,getProgramCacheKey:v,getUniforms:y,acquireProgram:M,releaseProgram:E,releaseShaderCache:b,programs:c,dispose:C}}function Qb(){let t=new WeakMap;function e(a){return t.has(a)}function n(a){let o=t.get(a);return o===void 0&&(o={},t.set(a,o)),o}function i(a){t.delete(a)}function r(a,o,l){t.get(a)[o]=l}function s(){t=new WeakMap}return{has:e,get:n,remove:i,update:r,dispose:s}}function Jb(t,e){return t.groupOrder!==e.groupOrder?t.groupOrder-e.groupOrder:t.renderOrder!==e.renderOrder?t.renderOrder-e.renderOrder:t.material.id!==e.material.id?t.material.id-e.material.id:t.materialVariant!==e.materialVariant?t.materialVariant-e.materialVariant:t.z!==e.z?t.z-e.z:t.id-e.id}function Ym(t,e){return t.groupOrder!==e.groupOrder?t.groupOrder-e.groupOrder:t.renderOrder!==e.renderOrder?t.renderOrder-e.renderOrder:t.z!==e.z?e.z-t.z:t.id-e.id}function Km(){const t=[];let e=0;const n=[],i=[],r=[];function s(){e=0,n.length=0,i.length=0,r.length=0}function a(u){let p=0;return u.isInstancedMesh&&(p+=2),u.isSkinnedMesh&&(p+=1),p}function o(u,p,g,S,v,d){let x=t[e];return x===void 0?(x={id:u.id,object:u,geometry:p,material:g,materialVariant:a(u),groupOrder:S,renderOrder:u.renderOrder,z:v,group:d},t[e]=x):(x.id=u.id,x.object=u,x.geometry=p,x.material=g,x.materialVariant=a(u),x.groupOrder=S,x.renderOrder=u.renderOrder,x.z=v,x.group=d),e++,x}function l(u,p,g,S,v,d){const x=o(u,p,g,S,v,d);g.transmission>0?i.push(x):g.transparent===!0?r.push(x):n.push(x)}function c(u,p,g,S,v,d){const x=o(u,p,g,S,v,d);g.transmission>0?i.unshift(x):g.transparent===!0?r.unshift(x):n.unshift(x)}function h(u,p,g){n.length>1&&n.sort(u||Jb),i.length>1&&i.sort(p||Ym),r.length>1&&r.sort(p||Ym),g&&(n.reverse(),i.reverse(),r.reverse())}function f(){for(let u=e,p=t.length;u<p;u++){const g=t[u];if(g.id===null)break;g.id=null,g.object=null,g.geometry=null,g.material=null,g.group=null}}return{opaque:n,transmissive:i,transparent:r,init:s,push:l,unshift:c,finish:f,sort:h}}function eT(){let t=new WeakMap;function e(i,r){const s=t.get(i);let a;return s===void 0?(a=new Km,t.set(i,[a])):r>=s.length?(a=new Km,s.push(a)):a=s[r],a}function n(){t=new WeakMap}return{get:e,dispose:n}}function tT(){const t={};return{get:function(e){if(t[e.id]!==void 0)return t[e.id];let n;switch(e.type){case"DirectionalLight":n={direction:new z,color:new Je};break;case"SpotLight":n={position:new z,direction:new z,color:new Je,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":n={position:new z,color:new Je,distance:0,decay:0};break;case"HemisphereLight":n={direction:new z,skyColor:new Je,groundColor:new Je};break;case"RectAreaLight":n={color:new Je,position:new z,halfWidth:new z,halfHeight:new z};break}return t[e.id]=n,n}}}function nT(){const t={};return{get:function(e){if(t[e.id]!==void 0)return t[e.id];let n;switch(e.type){case"DirectionalLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new at};break;case"SpotLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new at};break;case"PointLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new at,shadowCameraNear:1,shadowCameraFar:1e3};break}return t[e.id]=n,n}}}let iT=0;function rT(t,e){return(e.castShadow?2:0)-(t.castShadow?2:0)+(e.map?1:0)-(t.map?1:0)}function sT(t){const e=new tT,n=nT(),i={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let c=0;c<9;c++)i.probe.push(new z);const r=new z,s=new Pt,a=new Pt;function o(c){let h=0,f=0,u=0;for(let R=0;R<9;R++)i.probe[R].set(0,0,0);let p=0,g=0,S=0,v=0,d=0,x=0,y=0,M=0,E=0,b=0,C=0;c.sort(rT);for(let R=0,L=c.length;R<L;R++){const T=c[R],D=T.color,V=T.intensity,G=T.distance;let k=null;if(T.shadow&&T.shadow.map&&(T.shadow.map.texture.format===Wr?k=T.shadow.map.texture:k=T.shadow.map.depthTexture||T.shadow.map.texture),T.isAmbientLight)h+=D.r*V,f+=D.g*V,u+=D.b*V;else if(T.isLightProbe){for(let Z=0;Z<9;Z++)i.probe[Z].addScaledVector(T.sh.coefficients[Z],V);C++}else if(T.isDirectionalLight){const Z=e.get(T);if(Z.color.copy(T.color).multiplyScalar(T.intensity),T.castShadow){const B=T.shadow,U=n.get(T);U.shadowIntensity=B.intensity,U.shadowBias=B.bias,U.shadowNormalBias=B.normalBias,U.shadowRadius=B.radius,U.shadowMapSize=B.mapSize,i.directionalShadow[p]=U,i.directionalShadowMap[p]=k,i.directionalShadowMatrix[p]=T.shadow.matrix,x++}i.directional[p]=Z,p++}else if(T.isSpotLight){const Z=e.get(T);Z.position.setFromMatrixPosition(T.matrixWorld),Z.color.copy(D).multiplyScalar(V),Z.distance=G,Z.coneCos=Math.cos(T.angle),Z.penumbraCos=Math.cos(T.angle*(1-T.penumbra)),Z.decay=T.decay,i.spot[S]=Z;const B=T.shadow;if(T.map&&(i.spotLightMap[E]=T.map,E++,B.updateMatrices(T),T.castShadow&&b++),i.spotLightMatrix[S]=B.matrix,T.castShadow){const U=n.get(T);U.shadowIntensity=B.intensity,U.shadowBias=B.bias,U.shadowNormalBias=B.normalBias,U.shadowRadius=B.radius,U.shadowMapSize=B.mapSize,i.spotShadow[S]=U,i.spotShadowMap[S]=k,M++}S++}else if(T.isRectAreaLight){const Z=e.get(T);Z.color.copy(D).multiplyScalar(V),Z.halfWidth.set(T.width*.5,0,0),Z.halfHeight.set(0,T.height*.5,0),i.rectArea[v]=Z,v++}else if(T.isPointLight){const Z=e.get(T);if(Z.color.copy(T.color).multiplyScalar(T.intensity),Z.distance=T.distance,Z.decay=T.decay,T.castShadow){const B=T.shadow,U=n.get(T);U.shadowIntensity=B.intensity,U.shadowBias=B.bias,U.shadowNormalBias=B.normalBias,U.shadowRadius=B.radius,U.shadowMapSize=B.mapSize,U.shadowCameraNear=B.camera.near,U.shadowCameraFar=B.camera.far,i.pointShadow[g]=U,i.pointShadowMap[g]=k,i.pointShadowMatrix[g]=T.shadow.matrix,y++}i.point[g]=Z,g++}else if(T.isHemisphereLight){const Z=e.get(T);Z.skyColor.copy(T.color).multiplyScalar(V),Z.groundColor.copy(T.groundColor).multiplyScalar(V),i.hemi[d]=Z,d++}}v>0&&(t.has("OES_texture_float_linear")===!0?(i.rectAreaLTC1=Me.LTC_FLOAT_1,i.rectAreaLTC2=Me.LTC_FLOAT_2):(i.rectAreaLTC1=Me.LTC_HALF_1,i.rectAreaLTC2=Me.LTC_HALF_2)),i.ambient[0]=h,i.ambient[1]=f,i.ambient[2]=u;const _=i.hash;(_.directionalLength!==p||_.pointLength!==g||_.spotLength!==S||_.rectAreaLength!==v||_.hemiLength!==d||_.numDirectionalShadows!==x||_.numPointShadows!==y||_.numSpotShadows!==M||_.numSpotMaps!==E||_.numLightProbes!==C)&&(i.directional.length=p,i.spot.length=S,i.rectArea.length=v,i.point.length=g,i.hemi.length=d,i.directionalShadow.length=x,i.directionalShadowMap.length=x,i.pointShadow.length=y,i.pointShadowMap.length=y,i.spotShadow.length=M,i.spotShadowMap.length=M,i.directionalShadowMatrix.length=x,i.pointShadowMatrix.length=y,i.spotLightMatrix.length=M+E-b,i.spotLightMap.length=E,i.numSpotLightShadowsWithMaps=b,i.numLightProbes=C,_.directionalLength=p,_.pointLength=g,_.spotLength=S,_.rectAreaLength=v,_.hemiLength=d,_.numDirectionalShadows=x,_.numPointShadows=y,_.numSpotShadows=M,_.numSpotMaps=E,_.numLightProbes=C,i.version=iT++)}function l(c,h){let f=0,u=0,p=0,g=0,S=0;const v=h.matrixWorldInverse;for(let d=0,x=c.length;d<x;d++){const y=c[d];if(y.isDirectionalLight){const M=i.directional[f];M.direction.setFromMatrixPosition(y.matrixWorld),r.setFromMatrixPosition(y.target.matrixWorld),M.direction.sub(r),M.direction.transformDirection(v),f++}else if(y.isSpotLight){const M=i.spot[p];M.position.setFromMatrixPosition(y.matrixWorld),M.position.applyMatrix4(v),M.direction.setFromMatrixPosition(y.matrixWorld),r.setFromMatrixPosition(y.target.matrixWorld),M.direction.sub(r),M.direction.transformDirection(v),p++}else if(y.isRectAreaLight){const M=i.rectArea[g];M.position.setFromMatrixPosition(y.matrixWorld),M.position.applyMatrix4(v),a.identity(),s.copy(y.matrixWorld),s.premultiply(v),a.extractRotation(s),M.halfWidth.set(y.width*.5,0,0),M.halfHeight.set(0,y.height*.5,0),M.halfWidth.applyMatrix4(a),M.halfHeight.applyMatrix4(a),g++}else if(y.isPointLight){const M=i.point[u];M.position.setFromMatrixPosition(y.matrixWorld),M.position.applyMatrix4(v),u++}else if(y.isHemisphereLight){const M=i.hemi[S];M.direction.setFromMatrixPosition(y.matrixWorld),M.direction.transformDirection(v),S++}}}return{setup:o,setupView:l,state:i}}function Zm(t){const e=new sT(t),n=[],i=[],r=[];function s(u){f.camera=u,n.length=0,i.length=0,r.length=0}function a(u){n.push(u)}function o(u){i.push(u)}function l(u){r.push(u)}function c(){e.setup(n)}function h(u){e.setupView(n,u)}const f={lightsArray:n,shadowsArray:i,lightProbeGridArray:r,camera:null,lights:e,transmissionRenderTarget:{},textureUnits:0};return{init:s,state:f,setupLights:c,setupLightsView:h,pushLight:a,pushShadow:o,pushLightProbeGrid:l}}function aT(t){let e=new WeakMap;function n(r,s=0){const a=e.get(r);let o;return a===void 0?(o=new Zm(t),e.set(r,[o])):s>=a.length?(o=new Zm(t),a.push(o)):o=a[s],o}function i(){e=new WeakMap}return{get:n,dispose:i}}const oT=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,lT=`uniform sampler2D shadow_pass;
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
}`,cT=[new z(1,0,0),new z(-1,0,0),new z(0,1,0),new z(0,-1,0),new z(0,0,1),new z(0,0,-1)],uT=[new z(0,-1,0),new z(0,-1,0),new z(0,0,1),new z(0,0,-1),new z(0,-1,0),new z(0,-1,0)],Qm=new Pt,ha=new z,bu=new z;function dT(t,e,n){let i=new $x;const r=new at,s=new at,a=new At,o=new E1,l=new b1,c={},h=n.maxTextureSize,f={[gr]:gn,[gn]:gr,[di]:di},u=new _i({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new at},radius:{value:4}},vertexShader:oT,fragmentShader:lT}),p=u.clone();p.defines.HORIZONTAL_PASS=1;const g=new ln;g.setAttribute("position",new bn(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const S=new zn(g,u),v=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=pl;let d=this.type;this.render=function(b,C,_){if(v.enabled===!1||v.autoUpdate===!1&&v.needsUpdate===!1||b.length===0)return;this.type===Jy&&(We("WebGLShadowMap: PCFSoftShadowMap has been deprecated. Using PCFShadowMap instead."),this.type=pl);const R=t.getRenderTarget(),L=t.getActiveCubeFace(),T=t.getActiveMipmapLevel(),D=t.state;D.setBlending(Li),D.buffers.depth.getReversed()===!0?D.buffers.color.setClear(0,0,0,0):D.buffers.color.setClear(1,1,1,1),D.buffers.depth.setTest(!0),D.setScissorTest(!1);const V=d!==this.type;V&&C.traverse(function(G){G.material&&(Array.isArray(G.material)?G.material.forEach(k=>k.needsUpdate=!0):G.material.needsUpdate=!0)});for(let G=0,k=b.length;G<k;G++){const Z=b[G],B=Z.shadow;if(B===void 0){We("WebGLShadowMap:",Z,"has no shadow.");continue}if(B.autoUpdate===!1&&B.needsUpdate===!1)continue;r.copy(B.mapSize);const U=B.getFrameExtents();r.multiply(U),s.copy(B.mapSize),(r.x>h||r.y>h)&&(r.x>h&&(s.x=Math.floor(h/U.x),r.x=s.x*U.x,B.mapSize.x=s.x),r.y>h&&(s.y=Math.floor(h/U.y),r.y=s.y*U.y,B.mapSize.y=s.y));const q=t.state.buffers.depth.getReversed();if(B.camera._reversedDepth=q,B.map===null||V===!0){if(B.map!==null&&(B.map.depthTexture!==null&&(B.map.depthTexture.dispose(),B.map.depthTexture=null),B.map.dispose()),this.type===ya){if(Z.isPointLight){We("WebGLShadowMap: VSM shadow maps are not supported for PointLights. Use PCF or BasicShadowMap instead.");continue}B.map=new xi(r.x,r.y,{format:Wr,type:Oi,minFilter:Jt,magFilter:Jt,generateMipmaps:!1}),B.map.texture.name=Z.name+".shadowMap",B.map.depthTexture=new js(r.x,r.y,fi),B.map.depthTexture.name=Z.name+".shadowMapDepth",B.map.depthTexture.format=Bi,B.map.depthTexture.compareFunction=null,B.map.depthTexture.minFilter=Wt,B.map.depthTexture.magFilter=Wt}else Z.isPointLight?(B.map=new tv(r.x),B.map.depthTexture=new v1(r.x,vi)):(B.map=new xi(r.x,r.y),B.map.depthTexture=new js(r.x,r.y,vi)),B.map.depthTexture.name=Z.name+".shadowMap",B.map.depthTexture.format=Bi,this.type===pl?(B.map.depthTexture.compareFunction=q?xh:gh,B.map.depthTexture.minFilter=Jt,B.map.depthTexture.magFilter=Jt):(B.map.depthTexture.compareFunction=null,B.map.depthTexture.minFilter=Wt,B.map.depthTexture.magFilter=Wt);B.camera.updateProjectionMatrix()}const ne=B.map.isWebGLCubeRenderTarget?6:1;for(let ce=0;ce<ne;ce++){if(B.map.isWebGLCubeRenderTarget)t.setRenderTarget(B.map,ce),t.clear();else{ce===0&&(t.setRenderTarget(B.map),t.clear());const ue=B.getViewport(ce);a.set(s.x*ue.x,s.y*ue.y,s.x*ue.z,s.y*ue.w),D.viewport(a)}if(Z.isPointLight){const ue=B.camera,Le=B.matrix,Ye=Z.distance||ue.far;Ye!==ue.far&&(ue.far=Ye,ue.updateProjectionMatrix()),ha.setFromMatrixPosition(Z.matrixWorld),ue.position.copy(ha),bu.copy(ue.position),bu.add(cT[ce]),ue.up.copy(uT[ce]),ue.lookAt(bu),ue.updateMatrixWorld(),Le.makeTranslation(-ha.x,-ha.y,-ha.z),Qm.multiplyMatrices(ue.projectionMatrix,ue.matrixWorldInverse),B._frustum.setFromProjectionMatrix(Qm,ue.coordinateSystem,ue.reversedDepth)}else B.updateMatrices(Z);i=B.getFrustum(),M(C,_,B.camera,Z,this.type)}B.isPointLightShadow!==!0&&this.type===ya&&x(B,_),B.needsUpdate=!1}d=this.type,v.needsUpdate=!1,t.setRenderTarget(R,L,T)};function x(b,C){const _=e.update(S);u.defines.VSM_SAMPLES!==b.blurSamples&&(u.defines.VSM_SAMPLES=b.blurSamples,p.defines.VSM_SAMPLES=b.blurSamples,u.needsUpdate=!0,p.needsUpdate=!0),b.mapPass===null&&(b.mapPass=new xi(r.x,r.y,{format:Wr,type:Oi})),u.uniforms.shadow_pass.value=b.map.depthTexture,u.uniforms.resolution.value=b.mapSize,u.uniforms.radius.value=b.radius,t.setRenderTarget(b.mapPass),t.clear(),t.renderBufferDirect(C,null,_,u,S,null),p.uniforms.shadow_pass.value=b.mapPass.texture,p.uniforms.resolution.value=b.mapSize,p.uniforms.radius.value=b.radius,t.setRenderTarget(b.map),t.clear(),t.renderBufferDirect(C,null,_,p,S,null)}function y(b,C,_,R){let L=null;const T=_.isPointLight===!0?b.customDistanceMaterial:b.customDepthMaterial;if(T!==void 0)L=T;else if(L=_.isPointLight===!0?l:o,t.localClippingEnabled&&C.clipShadows===!0&&Array.isArray(C.clippingPlanes)&&C.clippingPlanes.length!==0||C.displacementMap&&C.displacementScale!==0||C.alphaMap&&C.alphaTest>0||C.map&&C.alphaTest>0||C.alphaToCoverage===!0){const D=L.uuid,V=C.uuid;let G=c[D];G===void 0&&(G={},c[D]=G);let k=G[V];k===void 0&&(k=L.clone(),G[V]=k,C.addEventListener("dispose",E)),L=k}if(L.visible=C.visible,L.wireframe=C.wireframe,R===ya?L.side=C.shadowSide!==null?C.shadowSide:C.side:L.side=C.shadowSide!==null?C.shadowSide:f[C.side],L.alphaMap=C.alphaMap,L.alphaTest=C.alphaToCoverage===!0?.5:C.alphaTest,L.map=C.map,L.clipShadows=C.clipShadows,L.clippingPlanes=C.clippingPlanes,L.clipIntersection=C.clipIntersection,L.displacementMap=C.displacementMap,L.displacementScale=C.displacementScale,L.displacementBias=C.displacementBias,L.wireframeLinewidth=C.wireframeLinewidth,L.linewidth=C.linewidth,_.isPointLight===!0&&L.isMeshDistanceMaterial===!0){const D=t.properties.get(L);D.light=_}return L}function M(b,C,_,R,L){if(b.visible===!1)return;if(b.layers.test(C.layers)&&(b.isMesh||b.isLine||b.isPoints)&&(b.castShadow||b.receiveShadow&&L===ya)&&(!b.frustumCulled||i.intersectsObject(b))){b.modelViewMatrix.multiplyMatrices(_.matrixWorldInverse,b.matrixWorld);const V=e.update(b),G=b.material;if(Array.isArray(G)){const k=V.groups;for(let Z=0,B=k.length;Z<B;Z++){const U=k[Z],q=G[U.materialIndex];if(q&&q.visible){const ne=y(b,q,R,L);b.onBeforeShadow(t,b,C,_,V,ne,U),t.renderBufferDirect(_,null,V,ne,b,U),b.onAfterShadow(t,b,C,_,V,ne,U)}}}else if(G.visible){const k=y(b,G,R,L);b.onBeforeShadow(t,b,C,_,V,k,null),t.renderBufferDirect(_,null,V,k,b,null),b.onAfterShadow(t,b,C,_,V,k,null)}}const D=b.children;for(let V=0,G=D.length;V<G;V++)M(D[V],C,_,R,L)}function E(b){b.target.removeEventListener("dispose",E);for(const _ in c){const R=c[_],L=b.target.uuid;L in R&&(R[L].dispose(),delete R[L])}}}function fT(t,e){function n(){let P=!1;const J=new At;let $=null;const oe=new At(0,0,0,0);return{setMask:function(Se){$!==Se&&!P&&(t.colorMask(Se,Se,Se,Se),$=Se)},setLocked:function(Se){P=Se},setClear:function(Se,le,De,Te,ut){ut===!0&&(Se*=Te,le*=Te,De*=Te),J.set(Se,le,De,Te),oe.equals(J)===!1&&(t.clearColor(Se,le,De,Te),oe.copy(J))},reset:function(){P=!1,$=null,oe.set(-1,0,0,0)}}}function i(){let P=!1,J=!1,$=null,oe=null,Se=null;return{setReversed:function(le){if(J!==le){const De=e.get("EXT_clip_control");le?De.clipControlEXT(De.LOWER_LEFT_EXT,De.ZERO_TO_ONE_EXT):De.clipControlEXT(De.LOWER_LEFT_EXT,De.NEGATIVE_ONE_TO_ONE_EXT),J=le;const Te=Se;Se=null,this.setClear(Te)}},getReversed:function(){return J},setTest:function(le){le?ae(t.DEPTH_TEST):fe(t.DEPTH_TEST)},setMask:function(le){$!==le&&!P&&(t.depthMask(le),$=le)},setFunc:function(le){if(J&&(le=LS[le]),oe!==le){switch(le){case Md:t.depthFunc(t.NEVER);break;case wd:t.depthFunc(t.ALWAYS);break;case Ed:t.depthFunc(t.LESS);break;case Gs:t.depthFunc(t.LEQUAL);break;case bd:t.depthFunc(t.EQUAL);break;case Td:t.depthFunc(t.GEQUAL);break;case Ad:t.depthFunc(t.GREATER);break;case Cd:t.depthFunc(t.NOTEQUAL);break;default:t.depthFunc(t.LEQUAL)}oe=le}},setLocked:function(le){P=le},setClear:function(le){Se!==le&&(Se=le,J&&(le=1-le),t.clearDepth(le))},reset:function(){P=!1,$=null,oe=null,Se=null,J=!1}}}function r(){let P=!1,J=null,$=null,oe=null,Se=null,le=null,De=null,Te=null,ut=null;return{setTest:function(et){P||(et?ae(t.STENCIL_TEST):fe(t.STENCIL_TEST))},setMask:function(et){J!==et&&!P&&(t.stencilMask(et),J=et)},setFunc:function(et,Nn,ii){($!==et||oe!==Nn||Se!==ii)&&(t.stencilFunc(et,Nn,ii),$=et,oe=Nn,Se=ii)},setOp:function(et,Nn,ii){(le!==et||De!==Nn||Te!==ii)&&(t.stencilOp(et,Nn,ii),le=et,De=Nn,Te=ii)},setLocked:function(et){P=et},setClear:function(et){ut!==et&&(t.clearStencil(et),ut=et)},reset:function(){P=!1,J=null,$=null,oe=null,Se=null,le=null,De=null,Te=null,ut=null}}}const s=new n,a=new i,o=new r,l=new WeakMap,c=new WeakMap;let h={},f={},u={},p=new WeakMap,g=[],S=null,v=!1,d=null,x=null,y=null,M=null,E=null,b=null,C=null,_=new Je(0,0,0),R=0,L=!1,T=null,D=null,V=null,G=null,k=null;const Z=t.getParameter(t.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let B=!1,U=0;const q=t.getParameter(t.VERSION);q.indexOf("WebGL")!==-1?(U=parseFloat(/^WebGL (\d)/.exec(q)[1]),B=U>=1):q.indexOf("OpenGL ES")!==-1&&(U=parseFloat(/^OpenGL ES (\d)/.exec(q)[1]),B=U>=2);let ne=null,ce={};const ue=t.getParameter(t.SCISSOR_BOX),Le=t.getParameter(t.VIEWPORT),Ye=new At().fromArray(ue),Be=new At().fromArray(Le);function Q(P,J,$,oe){const Se=new Uint8Array(4),le=t.createTexture();t.bindTexture(P,le),t.texParameteri(P,t.TEXTURE_MIN_FILTER,t.NEAREST),t.texParameteri(P,t.TEXTURE_MAG_FILTER,t.NEAREST);for(let De=0;De<$;De++)P===t.TEXTURE_3D||P===t.TEXTURE_2D_ARRAY?t.texImage3D(J,0,t.RGBA,1,1,oe,0,t.RGBA,t.UNSIGNED_BYTE,Se):t.texImage2D(J+De,0,t.RGBA,1,1,0,t.RGBA,t.UNSIGNED_BYTE,Se);return le}const se={};se[t.TEXTURE_2D]=Q(t.TEXTURE_2D,t.TEXTURE_2D,1),se[t.TEXTURE_CUBE_MAP]=Q(t.TEXTURE_CUBE_MAP,t.TEXTURE_CUBE_MAP_POSITIVE_X,6),se[t.TEXTURE_2D_ARRAY]=Q(t.TEXTURE_2D_ARRAY,t.TEXTURE_2D_ARRAY,1,1),se[t.TEXTURE_3D]=Q(t.TEXTURE_3D,t.TEXTURE_3D,1,1),s.setClear(0,0,0,1),a.setClear(1),o.setClear(0),ae(t.DEPTH_TEST),a.setFunc(Gs),he(!1),je(Qp),ae(t.CULL_FACE),K(Li);function ae(P){h[P]!==!0&&(t.enable(P),h[P]=!0)}function fe(P){h[P]!==!1&&(t.disable(P),h[P]=!1)}function Ae(P,J){return u[P]!==J?(t.bindFramebuffer(P,J),u[P]=J,P===t.DRAW_FRAMEBUFFER&&(u[t.FRAMEBUFFER]=J),P===t.FRAMEBUFFER&&(u[t.DRAW_FRAMEBUFFER]=J),!0):!1}function ge(P,J){let $=g,oe=!1;if(P){$=p.get(J),$===void 0&&($=[],p.set(J,$));const Se=P.textures;if($.length!==Se.length||$[0]!==t.COLOR_ATTACHMENT0){for(let le=0,De=Se.length;le<De;le++)$[le]=t.COLOR_ATTACHMENT0+le;$.length=Se.length,oe=!0}}else $[0]!==t.BACK&&($[0]=t.BACK,oe=!0);oe&&t.drawBuffers($)}function qe(P){return S!==P?(t.useProgram(P),S=P,!0):!1}const Ve={[Rr]:t.FUNC_ADD,[tS]:t.FUNC_SUBTRACT,[nS]:t.FUNC_REVERSE_SUBTRACT};Ve[iS]=t.MIN,Ve[rS]=t.MAX;const Xe={[sS]:t.ZERO,[aS]:t.ONE,[oS]:t.SRC_COLOR,[yd]:t.SRC_ALPHA,[hS]:t.SRC_ALPHA_SATURATE,[dS]:t.DST_COLOR,[cS]:t.DST_ALPHA,[lS]:t.ONE_MINUS_SRC_COLOR,[Sd]:t.ONE_MINUS_SRC_ALPHA,[fS]:t.ONE_MINUS_DST_COLOR,[uS]:t.ONE_MINUS_DST_ALPHA,[pS]:t.CONSTANT_COLOR,[mS]:t.ONE_MINUS_CONSTANT_COLOR,[gS]:t.CONSTANT_ALPHA,[xS]:t.ONE_MINUS_CONSTANT_ALPHA};function K(P,J,$,oe,Se,le,De,Te,ut,et){if(P===Li){v===!0&&(fe(t.BLEND),v=!1);return}if(v===!1&&(ae(t.BLEND),v=!0),P!==eS){if(P!==d||et!==L){if((x!==Rr||E!==Rr)&&(t.blendEquation(t.FUNC_ADD),x=Rr,E=Rr),et)switch(P){case Ds:t.blendFuncSeparate(t.ONE,t.ONE_MINUS_SRC_ALPHA,t.ONE,t.ONE_MINUS_SRC_ALPHA);break;case Cr:t.blendFunc(t.ONE,t.ONE);break;case Jp:t.blendFuncSeparate(t.ZERO,t.ONE_MINUS_SRC_COLOR,t.ZERO,t.ONE);break;case em:t.blendFuncSeparate(t.DST_COLOR,t.ONE_MINUS_SRC_ALPHA,t.ZERO,t.ONE);break;default:lt("WebGLState: Invalid blending: ",P);break}else switch(P){case Ds:t.blendFuncSeparate(t.SRC_ALPHA,t.ONE_MINUS_SRC_ALPHA,t.ONE,t.ONE_MINUS_SRC_ALPHA);break;case Cr:t.blendFuncSeparate(t.SRC_ALPHA,t.ONE,t.ONE,t.ONE);break;case Jp:lt("WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case em:lt("WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:lt("WebGLState: Invalid blending: ",P);break}y=null,M=null,b=null,C=null,_.set(0,0,0),R=0,d=P,L=et}return}Se=Se||J,le=le||$,De=De||oe,(J!==x||Se!==E)&&(t.blendEquationSeparate(Ve[J],Ve[Se]),x=J,E=Se),($!==y||oe!==M||le!==b||De!==C)&&(t.blendFuncSeparate(Xe[$],Xe[oe],Xe[le],Xe[De]),y=$,M=oe,b=le,C=De),(Te.equals(_)===!1||ut!==R)&&(t.blendColor(Te.r,Te.g,Te.b,ut),_.copy(Te),R=ut),d=P,L=!1}function me(P,J){P.side===di?fe(t.CULL_FACE):ae(t.CULL_FACE);let $=P.side===gn;J&&($=!$),he($),P.blending===Ds&&P.transparent===!1?K(Li):K(P.blending,P.blendEquation,P.blendSrc,P.blendDst,P.blendEquationAlpha,P.blendSrcAlpha,P.blendDstAlpha,P.blendColor,P.blendAlpha,P.premultipliedAlpha),a.setFunc(P.depthFunc),a.setTest(P.depthTest),a.setMask(P.depthWrite),s.setMask(P.colorWrite);const oe=P.stencilWrite;o.setTest(oe),oe&&(o.setMask(P.stencilWriteMask),o.setFunc(P.stencilFunc,P.stencilRef,P.stencilFuncMask),o.setOp(P.stencilFail,P.stencilZFail,P.stencilZPass)),Ce(P.polygonOffset,P.polygonOffsetFactor,P.polygonOffsetUnits),P.alphaToCoverage===!0?ae(t.SAMPLE_ALPHA_TO_COVERAGE):fe(t.SAMPLE_ALPHA_TO_COVERAGE)}function he(P){T!==P&&(P?t.frontFace(t.CW):t.frontFace(t.CCW),T=P)}function je(P){P!==Zy?(ae(t.CULL_FACE),P!==D&&(P===Qp?t.cullFace(t.BACK):P===Qy?t.cullFace(t.FRONT):t.cullFace(t.FRONT_AND_BACK))):fe(t.CULL_FACE),D=P}function Ee(P){P!==V&&(B&&t.lineWidth(P),V=P)}function Ce(P,J,$){P?(ae(t.POLYGON_OFFSET_FILL),(G!==J||k!==$)&&(G=J,k=$,a.getReversed()&&(J=-J),t.polygonOffset(J,$))):fe(t.POLYGON_OFFSET_FILL)}function ze(P){P?ae(t.SCISSOR_TEST):fe(t.SCISSOR_TEST)}function it(P){P===void 0&&(P=t.TEXTURE0+Z-1),ne!==P&&(t.activeTexture(P),ne=P)}function I(P,J,$){$===void 0&&(ne===null?$=t.TEXTURE0+Z-1:$=ne);let oe=ce[$];oe===void 0&&(oe={type:void 0,texture:void 0},ce[$]=oe),(oe.type!==P||oe.texture!==J)&&(ne!==$&&(t.activeTexture($),ne=$),t.bindTexture(P,J||se[P]),oe.type=P,oe.texture=J)}function It(){const P=ce[ne];P!==void 0&&P.type!==void 0&&(t.bindTexture(P.type,null),P.type=void 0,P.texture=void 0)}function rt(){try{t.compressedTexImage2D(...arguments)}catch(P){lt("WebGLState:",P)}}function N(){try{t.compressedTexImage3D(...arguments)}catch(P){lt("WebGLState:",P)}}function w(){try{t.texSubImage2D(...arguments)}catch(P){lt("WebGLState:",P)}}function O(){try{t.texSubImage3D(...arguments)}catch(P){lt("WebGLState:",P)}}function H(){try{t.compressedTexSubImage2D(...arguments)}catch(P){lt("WebGLState:",P)}}function ee(){try{t.compressedTexSubImage3D(...arguments)}catch(P){lt("WebGLState:",P)}}function pe(){try{t.texStorage2D(...arguments)}catch(P){lt("WebGLState:",P)}}function xe(){try{t.texStorage3D(...arguments)}catch(P){lt("WebGLState:",P)}}function te(){try{t.texImage2D(...arguments)}catch(P){lt("WebGLState:",P)}}function re(){try{t.texImage3D(...arguments)}catch(P){lt("WebGLState:",P)}}function ve(P){return f[P]!==void 0?f[P]:t.getParameter(P)}function Ie(P,J){f[P]!==J&&(t.pixelStorei(P,J),f[P]=J)}function ye(P){Ye.equals(P)===!1&&(t.scissor(P.x,P.y,P.z,P.w),Ye.copy(P))}function _e(P){Be.equals(P)===!1&&(t.viewport(P.x,P.y,P.z,P.w),Be.copy(P))}function Fe(P,J){let $=c.get(J);$===void 0&&($=new WeakMap,c.set(J,$));let oe=$.get(P);oe===void 0&&(oe=t.getUniformBlockIndex(J,P.name),$.set(P,oe))}function He(P,J){const oe=c.get(J).get(P);l.get(J)!==oe&&(t.uniformBlockBinding(J,oe,P.__bindingPointIndex),l.set(J,oe))}function ie(){t.disable(t.BLEND),t.disable(t.CULL_FACE),t.disable(t.DEPTH_TEST),t.disable(t.POLYGON_OFFSET_FILL),t.disable(t.SCISSOR_TEST),t.disable(t.STENCIL_TEST),t.disable(t.SAMPLE_ALPHA_TO_COVERAGE),t.blendEquation(t.FUNC_ADD),t.blendFunc(t.ONE,t.ZERO),t.blendFuncSeparate(t.ONE,t.ZERO,t.ONE,t.ZERO),t.blendColor(0,0,0,0),t.colorMask(!0,!0,!0,!0),t.clearColor(0,0,0,0),t.depthMask(!0),t.depthFunc(t.LESS),a.setReversed(!1),t.clearDepth(1),t.stencilMask(4294967295),t.stencilFunc(t.ALWAYS,0,4294967295),t.stencilOp(t.KEEP,t.KEEP,t.KEEP),t.clearStencil(0),t.cullFace(t.BACK),t.frontFace(t.CCW),t.polygonOffset(0,0),t.activeTexture(t.TEXTURE0),t.bindFramebuffer(t.FRAMEBUFFER,null),t.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),t.bindFramebuffer(t.READ_FRAMEBUFFER,null),t.useProgram(null),t.lineWidth(1),t.scissor(0,0,t.canvas.width,t.canvas.height),t.viewport(0,0,t.canvas.width,t.canvas.height),t.pixelStorei(t.PACK_ALIGNMENT,4),t.pixelStorei(t.UNPACK_ALIGNMENT,4),t.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,!1),t.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),t.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,t.BROWSER_DEFAULT_WEBGL),t.pixelStorei(t.PACK_ROW_LENGTH,0),t.pixelStorei(t.PACK_SKIP_PIXELS,0),t.pixelStorei(t.PACK_SKIP_ROWS,0),t.pixelStorei(t.UNPACK_ROW_LENGTH,0),t.pixelStorei(t.UNPACK_IMAGE_HEIGHT,0),t.pixelStorei(t.UNPACK_SKIP_PIXELS,0),t.pixelStorei(t.UNPACK_SKIP_ROWS,0),t.pixelStorei(t.UNPACK_SKIP_IMAGES,0),h={},f={},ne=null,ce={},u={},p=new WeakMap,g=[],S=null,v=!1,d=null,x=null,y=null,M=null,E=null,b=null,C=null,_=new Je(0,0,0),R=0,L=!1,T=null,D=null,V=null,G=null,k=null,Ye.set(0,0,t.canvas.width,t.canvas.height),Be.set(0,0,t.canvas.width,t.canvas.height),s.reset(),a.reset(),o.reset()}return{buffers:{color:s,depth:a,stencil:o},enable:ae,disable:fe,bindFramebuffer:Ae,drawBuffers:ge,useProgram:qe,setBlending:K,setMaterial:me,setFlipSided:he,setCullFace:je,setLineWidth:Ee,setPolygonOffset:Ce,setScissorTest:ze,activeTexture:it,bindTexture:I,unbindTexture:It,compressedTexImage2D:rt,compressedTexImage3D:N,texImage2D:te,texImage3D:re,pixelStorei:Ie,getParameter:ve,updateUBOMapping:Fe,uniformBlockBinding:He,texStorage2D:pe,texStorage3D:xe,texSubImage2D:w,texSubImage3D:O,compressedTexSubImage2D:H,compressedTexSubImage3D:ee,scissor:ye,viewport:_e,reset:ie}}function hT(t,e,n,i,r,s,a){const o=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,l=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),c=new at,h=new WeakMap,f=new Set;let u;const p=new WeakMap;let g=!1;try{g=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function S(N,w){return g?new OffscreenCanvas(N,w):Kl("canvas")}function v(N,w,O){let H=1;const ee=rt(N);if((ee.width>O||ee.height>O)&&(H=O/Math.max(ee.width,ee.height)),H<1)if(typeof HTMLImageElement<"u"&&N instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&N instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&N instanceof ImageBitmap||typeof VideoFrame<"u"&&N instanceof VideoFrame){const pe=Math.floor(H*ee.width),xe=Math.floor(H*ee.height);u===void 0&&(u=S(pe,xe));const te=w?S(pe,xe):u;return te.width=pe,te.height=xe,te.getContext("2d").drawImage(N,0,0,pe,xe),We("WebGLRenderer: Texture has been resized from ("+ee.width+"x"+ee.height+") to ("+pe+"x"+xe+")."),te}else return"data"in N&&We("WebGLRenderer: Image in DataTexture is too big ("+ee.width+"x"+ee.height+")."),N;return N}function d(N){return N.generateMipmaps}function x(N){t.generateMipmap(N)}function y(N){return N.isWebGLCubeRenderTarget?t.TEXTURE_CUBE_MAP:N.isWebGL3DRenderTarget?t.TEXTURE_3D:N.isWebGLArrayRenderTarget||N.isCompressedArrayTexture?t.TEXTURE_2D_ARRAY:t.TEXTURE_2D}function M(N,w,O,H,ee,pe=!1){if(N!==null){if(t[N]!==void 0)return t[N];We("WebGLRenderer: Attempt to use non-existing WebGL internal format '"+N+"'")}let xe;H&&(xe=e.get("EXT_texture_norm16"),xe||We("WebGLRenderer: Unable to use normalized textures without EXT_texture_norm16 extension"));let te=w;if(w===t.RED&&(O===t.FLOAT&&(te=t.R32F),O===t.HALF_FLOAT&&(te=t.R16F),O===t.UNSIGNED_BYTE&&(te=t.R8),O===t.UNSIGNED_SHORT&&xe&&(te=xe.R16_EXT),O===t.SHORT&&xe&&(te=xe.R16_SNORM_EXT)),w===t.RED_INTEGER&&(O===t.UNSIGNED_BYTE&&(te=t.R8UI),O===t.UNSIGNED_SHORT&&(te=t.R16UI),O===t.UNSIGNED_INT&&(te=t.R32UI),O===t.BYTE&&(te=t.R8I),O===t.SHORT&&(te=t.R16I),O===t.INT&&(te=t.R32I)),w===t.RG&&(O===t.FLOAT&&(te=t.RG32F),O===t.HALF_FLOAT&&(te=t.RG16F),O===t.UNSIGNED_BYTE&&(te=t.RG8),O===t.UNSIGNED_SHORT&&xe&&(te=xe.RG16_EXT),O===t.SHORT&&xe&&(te=xe.RG16_SNORM_EXT)),w===t.RG_INTEGER&&(O===t.UNSIGNED_BYTE&&(te=t.RG8UI),O===t.UNSIGNED_SHORT&&(te=t.RG16UI),O===t.UNSIGNED_INT&&(te=t.RG32UI),O===t.BYTE&&(te=t.RG8I),O===t.SHORT&&(te=t.RG16I),O===t.INT&&(te=t.RG32I)),w===t.RGB_INTEGER&&(O===t.UNSIGNED_BYTE&&(te=t.RGB8UI),O===t.UNSIGNED_SHORT&&(te=t.RGB16UI),O===t.UNSIGNED_INT&&(te=t.RGB32UI),O===t.BYTE&&(te=t.RGB8I),O===t.SHORT&&(te=t.RGB16I),O===t.INT&&(te=t.RGB32I)),w===t.RGBA_INTEGER&&(O===t.UNSIGNED_BYTE&&(te=t.RGBA8UI),O===t.UNSIGNED_SHORT&&(te=t.RGBA16UI),O===t.UNSIGNED_INT&&(te=t.RGBA32UI),O===t.BYTE&&(te=t.RGBA8I),O===t.SHORT&&(te=t.RGBA16I),O===t.INT&&(te=t.RGBA32I)),w===t.RGB&&(O===t.UNSIGNED_SHORT&&xe&&(te=xe.RGB16_EXT),O===t.SHORT&&xe&&(te=xe.RGB16_SNORM_EXT),O===t.UNSIGNED_INT_5_9_9_9_REV&&(te=t.RGB9_E5),O===t.UNSIGNED_INT_10F_11F_11F_REV&&(te=t.R11F_G11F_B10F)),w===t.RGBA){const re=pe?ql:st.getTransfer(ee);O===t.FLOAT&&(te=t.RGBA32F),O===t.HALF_FLOAT&&(te=t.RGBA16F),O===t.UNSIGNED_BYTE&&(te=re===dt?t.SRGB8_ALPHA8:t.RGBA8),O===t.UNSIGNED_SHORT&&xe&&(te=xe.RGBA16_EXT),O===t.SHORT&&xe&&(te=xe.RGBA16_SNORM_EXT),O===t.UNSIGNED_SHORT_4_4_4_4&&(te=t.RGBA4),O===t.UNSIGNED_SHORT_5_5_5_1&&(te=t.RGB5_A1)}return(te===t.R16F||te===t.R32F||te===t.RG16F||te===t.RG32F||te===t.RGBA16F||te===t.RGBA32F)&&e.get("EXT_color_buffer_float"),te}function E(N,w){let O;return N?w===null||w===vi||w===Qa?O=t.DEPTH24_STENCIL8:w===fi?O=t.DEPTH32F_STENCIL8:w===Za&&(O=t.DEPTH24_STENCIL8,We("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):w===null||w===vi||w===Qa?O=t.DEPTH_COMPONENT24:w===fi?O=t.DEPTH_COMPONENT32F:w===Za&&(O=t.DEPTH_COMPONENT16),O}function b(N,w){return d(N)===!0||N.isFramebufferTexture&&N.minFilter!==Wt&&N.minFilter!==Jt?Math.log2(Math.max(w.width,w.height))+1:N.mipmaps!==void 0&&N.mipmaps.length>0?N.mipmaps.length:N.isCompressedTexture&&Array.isArray(N.image)?w.mipmaps.length:1}function C(N){const w=N.target;w.removeEventListener("dispose",C),R(w),w.isVideoTexture&&h.delete(w),w.isHTMLTexture&&f.delete(w)}function _(N){const w=N.target;w.removeEventListener("dispose",_),T(w)}function R(N){const w=i.get(N);if(w.__webglInit===void 0)return;const O=N.source,H=p.get(O);if(H){const ee=H[w.__cacheKey];ee.usedTimes--,ee.usedTimes===0&&L(N),Object.keys(H).length===0&&p.delete(O)}i.remove(N)}function L(N){const w=i.get(N);t.deleteTexture(w.__webglTexture);const O=N.source,H=p.get(O);delete H[w.__cacheKey],a.memory.textures--}function T(N){const w=i.get(N);if(N.depthTexture&&(N.depthTexture.dispose(),i.remove(N.depthTexture)),N.isWebGLCubeRenderTarget)for(let H=0;H<6;H++){if(Array.isArray(w.__webglFramebuffer[H]))for(let ee=0;ee<w.__webglFramebuffer[H].length;ee++)t.deleteFramebuffer(w.__webglFramebuffer[H][ee]);else t.deleteFramebuffer(w.__webglFramebuffer[H]);w.__webglDepthbuffer&&t.deleteRenderbuffer(w.__webglDepthbuffer[H])}else{if(Array.isArray(w.__webglFramebuffer))for(let H=0;H<w.__webglFramebuffer.length;H++)t.deleteFramebuffer(w.__webglFramebuffer[H]);else t.deleteFramebuffer(w.__webglFramebuffer);if(w.__webglDepthbuffer&&t.deleteRenderbuffer(w.__webglDepthbuffer),w.__webglMultisampledFramebuffer&&t.deleteFramebuffer(w.__webglMultisampledFramebuffer),w.__webglColorRenderbuffer)for(let H=0;H<w.__webglColorRenderbuffer.length;H++)w.__webglColorRenderbuffer[H]&&t.deleteRenderbuffer(w.__webglColorRenderbuffer[H]);w.__webglDepthRenderbuffer&&t.deleteRenderbuffer(w.__webglDepthRenderbuffer)}const O=N.textures;for(let H=0,ee=O.length;H<ee;H++){const pe=i.get(O[H]);pe.__webglTexture&&(t.deleteTexture(pe.__webglTexture),a.memory.textures--),i.remove(O[H])}i.remove(N)}let D=0;function V(){D=0}function G(){return D}function k(N){D=N}function Z(){const N=D;return N>=r.maxTextures&&We("WebGLTextures: Trying to use "+N+" texture units while this GPU supports only "+r.maxTextures),D+=1,N}function B(N){const w=[];return w.push(N.wrapS),w.push(N.wrapT),w.push(N.wrapR||0),w.push(N.magFilter),w.push(N.minFilter),w.push(N.anisotropy),w.push(N.internalFormat),w.push(N.format),w.push(N.type),w.push(N.generateMipmaps),w.push(N.premultiplyAlpha),w.push(N.flipY),w.push(N.unpackAlignment),w.push(N.colorSpace),w.join()}function U(N,w){const O=i.get(N);if(N.isVideoTexture&&I(N),N.isRenderTargetTexture===!1&&N.isExternalTexture!==!0&&N.version>0&&O.__version!==N.version){const H=N.image;if(H===null)We("WebGLRenderer: Texture marked for update but no image data found.");else if(H.complete===!1)We("WebGLRenderer: Texture marked for update but image is incomplete");else{fe(O,N,w);return}}else N.isExternalTexture&&(O.__webglTexture=N.sourceTexture?N.sourceTexture:null);n.bindTexture(t.TEXTURE_2D,O.__webglTexture,t.TEXTURE0+w)}function q(N,w){const O=i.get(N);if(N.isRenderTargetTexture===!1&&N.version>0&&O.__version!==N.version){fe(O,N,w);return}else N.isExternalTexture&&(O.__webglTexture=N.sourceTexture?N.sourceTexture:null);n.bindTexture(t.TEXTURE_2D_ARRAY,O.__webglTexture,t.TEXTURE0+w)}function ne(N,w){const O=i.get(N);if(N.isRenderTargetTexture===!1&&N.version>0&&O.__version!==N.version){fe(O,N,w);return}n.bindTexture(t.TEXTURE_3D,O.__webglTexture,t.TEXTURE0+w)}function ce(N,w){const O=i.get(N);if(N.isCubeDepthTexture!==!0&&N.version>0&&O.__version!==N.version){Ae(O,N,w);return}n.bindTexture(t.TEXTURE_CUBE_MAP,O.__webglTexture,t.TEXTURE0+w)}const ue={[Rd]:t.REPEAT,[Ni]:t.CLAMP_TO_EDGE,[Nd]:t.MIRRORED_REPEAT},Le={[Wt]:t.NEAREST,[yS]:t.NEAREST_MIPMAP_NEAREST,[No]:t.NEAREST_MIPMAP_LINEAR,[Jt]:t.LINEAR,[Kc]:t.LINEAR_MIPMAP_NEAREST,[Ir]:t.LINEAR_MIPMAP_LINEAR},Ye={[wS]:t.NEVER,[CS]:t.ALWAYS,[ES]:t.LESS,[gh]:t.LEQUAL,[bS]:t.EQUAL,[xh]:t.GEQUAL,[TS]:t.GREATER,[AS]:t.NOTEQUAL};function Be(N,w){if(w.type===fi&&e.has("OES_texture_float_linear")===!1&&(w.magFilter===Jt||w.magFilter===Kc||w.magFilter===No||w.magFilter===Ir||w.minFilter===Jt||w.minFilter===Kc||w.minFilter===No||w.minFilter===Ir)&&We("WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),t.texParameteri(N,t.TEXTURE_WRAP_S,ue[w.wrapS]),t.texParameteri(N,t.TEXTURE_WRAP_T,ue[w.wrapT]),(N===t.TEXTURE_3D||N===t.TEXTURE_2D_ARRAY)&&t.texParameteri(N,t.TEXTURE_WRAP_R,ue[w.wrapR]),t.texParameteri(N,t.TEXTURE_MAG_FILTER,Le[w.magFilter]),t.texParameteri(N,t.TEXTURE_MIN_FILTER,Le[w.minFilter]),w.compareFunction&&(t.texParameteri(N,t.TEXTURE_COMPARE_MODE,t.COMPARE_REF_TO_TEXTURE),t.texParameteri(N,t.TEXTURE_COMPARE_FUNC,Ye[w.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(w.magFilter===Wt||w.minFilter!==No&&w.minFilter!==Ir||w.type===fi&&e.has("OES_texture_float_linear")===!1)return;if(w.anisotropy>1||i.get(w).__currentAnisotropy){const O=e.get("EXT_texture_filter_anisotropic");t.texParameterf(N,O.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(w.anisotropy,r.getMaxAnisotropy())),i.get(w).__currentAnisotropy=w.anisotropy}}}function Q(N,w){let O=!1;N.__webglInit===void 0&&(N.__webglInit=!0,w.addEventListener("dispose",C));const H=w.source;let ee=p.get(H);ee===void 0&&(ee={},p.set(H,ee));const pe=B(w);if(pe!==N.__cacheKey){ee[pe]===void 0&&(ee[pe]={texture:t.createTexture(),usedTimes:0},a.memory.textures++,O=!0),ee[pe].usedTimes++;const xe=ee[N.__cacheKey];xe!==void 0&&(ee[N.__cacheKey].usedTimes--,xe.usedTimes===0&&L(w)),N.__cacheKey=pe,N.__webglTexture=ee[pe].texture}return O}function se(N,w,O){return Math.floor(Math.floor(N/O)/w)}function ae(N,w,O,H){const pe=N.updateRanges;if(pe.length===0)n.texSubImage2D(t.TEXTURE_2D,0,0,0,w.width,w.height,O,H,w.data);else{pe.sort((Ie,ye)=>Ie.start-ye.start);let xe=0;for(let Ie=1;Ie<pe.length;Ie++){const ye=pe[xe],_e=pe[Ie],Fe=ye.start+ye.count,He=se(_e.start,w.width,4),ie=se(ye.start,w.width,4);_e.start<=Fe+1&&He===ie&&se(_e.start+_e.count-1,w.width,4)===He?ye.count=Math.max(ye.count,_e.start+_e.count-ye.start):(++xe,pe[xe]=_e)}pe.length=xe+1;const te=n.getParameter(t.UNPACK_ROW_LENGTH),re=n.getParameter(t.UNPACK_SKIP_PIXELS),ve=n.getParameter(t.UNPACK_SKIP_ROWS);n.pixelStorei(t.UNPACK_ROW_LENGTH,w.width);for(let Ie=0,ye=pe.length;Ie<ye;Ie++){const _e=pe[Ie],Fe=Math.floor(_e.start/4),He=Math.ceil(_e.count/4),ie=Fe%w.width,P=Math.floor(Fe/w.width),J=He,$=1;n.pixelStorei(t.UNPACK_SKIP_PIXELS,ie),n.pixelStorei(t.UNPACK_SKIP_ROWS,P),n.texSubImage2D(t.TEXTURE_2D,0,ie,P,J,$,O,H,w.data)}N.clearUpdateRanges(),n.pixelStorei(t.UNPACK_ROW_LENGTH,te),n.pixelStorei(t.UNPACK_SKIP_PIXELS,re),n.pixelStorei(t.UNPACK_SKIP_ROWS,ve)}}function fe(N,w,O){let H=t.TEXTURE_2D;(w.isDataArrayTexture||w.isCompressedArrayTexture)&&(H=t.TEXTURE_2D_ARRAY),w.isData3DTexture&&(H=t.TEXTURE_3D);const ee=Q(N,w),pe=w.source;n.bindTexture(H,N.__webglTexture,t.TEXTURE0+O);const xe=i.get(pe);if(pe.version!==xe.__version||ee===!0){if(n.activeTexture(t.TEXTURE0+O),(typeof ImageBitmap<"u"&&w.image instanceof ImageBitmap)===!1){const $=st.getPrimaries(st.workingColorSpace),oe=w.colorSpace===nr?null:st.getPrimaries(w.colorSpace),Se=w.colorSpace===nr||$===oe?t.NONE:t.BROWSER_DEFAULT_WEBGL;n.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,w.flipY),n.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,w.premultiplyAlpha),n.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,Se)}n.pixelStorei(t.UNPACK_ALIGNMENT,w.unpackAlignment);let re=v(w.image,!1,r.maxTextureSize);re=It(w,re);const ve=s.convert(w.format,w.colorSpace),Ie=s.convert(w.type);let ye=M(w.internalFormat,ve,Ie,w.normalized,w.colorSpace,w.isVideoTexture);Be(H,w);let _e;const Fe=w.mipmaps,He=w.isVideoTexture!==!0,ie=xe.__version===void 0||ee===!0,P=pe.dataReady,J=b(w,re);if(w.isDepthTexture)ye=E(w.format===Ur,w.type),ie&&(He?n.texStorage2D(t.TEXTURE_2D,1,ye,re.width,re.height):n.texImage2D(t.TEXTURE_2D,0,ye,re.width,re.height,0,ve,Ie,null));else if(w.isDataTexture)if(Fe.length>0){He&&ie&&n.texStorage2D(t.TEXTURE_2D,J,ye,Fe[0].width,Fe[0].height);for(let $=0,oe=Fe.length;$<oe;$++)_e=Fe[$],He?P&&n.texSubImage2D(t.TEXTURE_2D,$,0,0,_e.width,_e.height,ve,Ie,_e.data):n.texImage2D(t.TEXTURE_2D,$,ye,_e.width,_e.height,0,ve,Ie,_e.data);w.generateMipmaps=!1}else He?(ie&&n.texStorage2D(t.TEXTURE_2D,J,ye,re.width,re.height),P&&ae(w,re,ve,Ie)):n.texImage2D(t.TEXTURE_2D,0,ye,re.width,re.height,0,ve,Ie,re.data);else if(w.isCompressedTexture)if(w.isCompressedArrayTexture){He&&ie&&n.texStorage3D(t.TEXTURE_2D_ARRAY,J,ye,Fe[0].width,Fe[0].height,re.depth);for(let $=0,oe=Fe.length;$<oe;$++)if(_e=Fe[$],w.format!==Zn)if(ve!==null)if(He){if(P)if(w.layerUpdates.size>0){const Se=Rm(_e.width,_e.height,w.format,w.type);for(const le of w.layerUpdates){const De=_e.data.subarray(le*Se/_e.data.BYTES_PER_ELEMENT,(le+1)*Se/_e.data.BYTES_PER_ELEMENT);n.compressedTexSubImage3D(t.TEXTURE_2D_ARRAY,$,0,0,le,_e.width,_e.height,1,ve,De)}w.clearLayerUpdates()}else n.compressedTexSubImage3D(t.TEXTURE_2D_ARRAY,$,0,0,0,_e.width,_e.height,re.depth,ve,_e.data)}else n.compressedTexImage3D(t.TEXTURE_2D_ARRAY,$,ye,_e.width,_e.height,re.depth,0,_e.data,0,0);else We("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else He?P&&n.texSubImage3D(t.TEXTURE_2D_ARRAY,$,0,0,0,_e.width,_e.height,re.depth,ve,Ie,_e.data):n.texImage3D(t.TEXTURE_2D_ARRAY,$,ye,_e.width,_e.height,re.depth,0,ve,Ie,_e.data)}else{He&&ie&&n.texStorage2D(t.TEXTURE_2D,J,ye,Fe[0].width,Fe[0].height);for(let $=0,oe=Fe.length;$<oe;$++)_e=Fe[$],w.format!==Zn?ve!==null?He?P&&n.compressedTexSubImage2D(t.TEXTURE_2D,$,0,0,_e.width,_e.height,ve,_e.data):n.compressedTexImage2D(t.TEXTURE_2D,$,ye,_e.width,_e.height,0,_e.data):We("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):He?P&&n.texSubImage2D(t.TEXTURE_2D,$,0,0,_e.width,_e.height,ve,Ie,_e.data):n.texImage2D(t.TEXTURE_2D,$,ye,_e.width,_e.height,0,ve,Ie,_e.data)}else if(w.isDataArrayTexture)if(He){if(ie&&n.texStorage3D(t.TEXTURE_2D_ARRAY,J,ye,re.width,re.height,re.depth),P)if(w.layerUpdates.size>0){const $=Rm(re.width,re.height,w.format,w.type);for(const oe of w.layerUpdates){const Se=re.data.subarray(oe*$/re.data.BYTES_PER_ELEMENT,(oe+1)*$/re.data.BYTES_PER_ELEMENT);n.texSubImage3D(t.TEXTURE_2D_ARRAY,0,0,0,oe,re.width,re.height,1,ve,Ie,Se)}w.clearLayerUpdates()}else n.texSubImage3D(t.TEXTURE_2D_ARRAY,0,0,0,0,re.width,re.height,re.depth,ve,Ie,re.data)}else n.texImage3D(t.TEXTURE_2D_ARRAY,0,ye,re.width,re.height,re.depth,0,ve,Ie,re.data);else if(w.isData3DTexture)He?(ie&&n.texStorage3D(t.TEXTURE_3D,J,ye,re.width,re.height,re.depth),P&&n.texSubImage3D(t.TEXTURE_3D,0,0,0,0,re.width,re.height,re.depth,ve,Ie,re.data)):n.texImage3D(t.TEXTURE_3D,0,ye,re.width,re.height,re.depth,0,ve,Ie,re.data);else if(w.isFramebufferTexture){if(ie)if(He)n.texStorage2D(t.TEXTURE_2D,J,ye,re.width,re.height);else{let $=re.width,oe=re.height;for(let Se=0;Se<J;Se++)n.texImage2D(t.TEXTURE_2D,Se,ye,$,oe,0,ve,Ie,null),$>>=1,oe>>=1}}else if(w.isHTMLTexture){if("texElementImage2D"in t){const $=t.canvas;if($.hasAttribute("layoutsubtree")||$.setAttribute("layoutsubtree","true"),re.parentNode!==$){$.appendChild(re),f.add(w),$.onpaint=oe=>{const Se=oe.changedElements;for(const le of f)Se.includes(le.image)&&(le.needsUpdate=!0)},$.requestPaint();return}if(t.texElementImage2D.length===3)t.texElementImage2D(t.TEXTURE_2D,t.RGBA8,re);else{const Se=t.RGBA,le=t.RGBA,De=t.UNSIGNED_BYTE;t.texElementImage2D(t.TEXTURE_2D,0,Se,le,De,re)}t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MIN_FILTER,t.LINEAR),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE)}}else if(Fe.length>0){if(He&&ie){const $=rt(Fe[0]);n.texStorage2D(t.TEXTURE_2D,J,ye,$.width,$.height)}for(let $=0,oe=Fe.length;$<oe;$++)_e=Fe[$],He?P&&n.texSubImage2D(t.TEXTURE_2D,$,0,0,ve,Ie,_e):n.texImage2D(t.TEXTURE_2D,$,ye,ve,Ie,_e);w.generateMipmaps=!1}else if(He){if(ie){const $=rt(re);n.texStorage2D(t.TEXTURE_2D,J,ye,$.width,$.height)}P&&n.texSubImage2D(t.TEXTURE_2D,0,0,0,ve,Ie,re)}else n.texImage2D(t.TEXTURE_2D,0,ye,ve,Ie,re);d(w)&&x(H),xe.__version=pe.version,w.onUpdate&&w.onUpdate(w)}N.__version=w.version}function Ae(N,w,O){if(w.image.length!==6)return;const H=Q(N,w),ee=w.source;n.bindTexture(t.TEXTURE_CUBE_MAP,N.__webglTexture,t.TEXTURE0+O);const pe=i.get(ee);if(ee.version!==pe.__version||H===!0){n.activeTexture(t.TEXTURE0+O);const xe=st.getPrimaries(st.workingColorSpace),te=w.colorSpace===nr?null:st.getPrimaries(w.colorSpace),re=w.colorSpace===nr||xe===te?t.NONE:t.BROWSER_DEFAULT_WEBGL;n.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,w.flipY),n.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,w.premultiplyAlpha),n.pixelStorei(t.UNPACK_ALIGNMENT,w.unpackAlignment),n.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,re);const ve=w.isCompressedTexture||w.image[0].isCompressedTexture,Ie=w.image[0]&&w.image[0].isDataTexture,ye=[];for(let le=0;le<6;le++)!ve&&!Ie?ye[le]=v(w.image[le],!0,r.maxCubemapSize):ye[le]=Ie?w.image[le].image:w.image[le],ye[le]=It(w,ye[le]);const _e=ye[0],Fe=s.convert(w.format,w.colorSpace),He=s.convert(w.type),ie=M(w.internalFormat,Fe,He,w.normalized,w.colorSpace),P=w.isVideoTexture!==!0,J=pe.__version===void 0||H===!0,$=ee.dataReady;let oe=b(w,_e);Be(t.TEXTURE_CUBE_MAP,w);let Se;if(ve){P&&J&&n.texStorage2D(t.TEXTURE_CUBE_MAP,oe,ie,_e.width,_e.height);for(let le=0;le<6;le++){Se=ye[le].mipmaps;for(let De=0;De<Se.length;De++){const Te=Se[De];w.format!==Zn?Fe!==null?P?$&&n.compressedTexSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De,0,0,Te.width,Te.height,Fe,Te.data):n.compressedTexImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De,ie,Te.width,Te.height,0,Te.data):We("WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):P?$&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De,0,0,Te.width,Te.height,Fe,He,Te.data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De,ie,Te.width,Te.height,0,Fe,He,Te.data)}}}else{if(Se=w.mipmaps,P&&J){Se.length>0&&oe++;const le=rt(ye[0]);n.texStorage2D(t.TEXTURE_CUBE_MAP,oe,ie,le.width,le.height)}for(let le=0;le<6;le++)if(Ie){P?$&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,0,0,0,ye[le].width,ye[le].height,Fe,He,ye[le].data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,0,ie,ye[le].width,ye[le].height,0,Fe,He,ye[le].data);for(let De=0;De<Se.length;De++){const ut=Se[De].image[le].image;P?$&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De+1,0,0,ut.width,ut.height,Fe,He,ut.data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De+1,ie,ut.width,ut.height,0,Fe,He,ut.data)}}else{P?$&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,0,0,0,Fe,He,ye[le]):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,0,ie,Fe,He,ye[le]);for(let De=0;De<Se.length;De++){const Te=Se[De];P?$&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De+1,0,0,Fe,He,Te.image[le]):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+le,De+1,ie,Fe,He,Te.image[le])}}}d(w)&&x(t.TEXTURE_CUBE_MAP),pe.__version=ee.version,w.onUpdate&&w.onUpdate(w)}N.__version=w.version}function ge(N,w,O,H,ee,pe){const xe=s.convert(O.format,O.colorSpace),te=s.convert(O.type),re=M(O.internalFormat,xe,te,O.normalized,O.colorSpace),ve=i.get(w),Ie=i.get(O);if(Ie.__renderTarget=w,!ve.__hasExternalTextures){const ye=Math.max(1,w.width>>pe),_e=Math.max(1,w.height>>pe);ee===t.TEXTURE_3D||ee===t.TEXTURE_2D_ARRAY?n.texImage3D(ee,pe,re,ye,_e,w.depth,0,xe,te,null):n.texImage2D(ee,pe,re,ye,_e,0,xe,te,null)}n.bindFramebuffer(t.FRAMEBUFFER,N),it(w)?o.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,H,ee,Ie.__webglTexture,0,ze(w)):(ee===t.TEXTURE_2D||ee>=t.TEXTURE_CUBE_MAP_POSITIVE_X&&ee<=t.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&t.framebufferTexture2D(t.FRAMEBUFFER,H,ee,Ie.__webglTexture,pe),n.bindFramebuffer(t.FRAMEBUFFER,null)}function qe(N,w,O){if(t.bindRenderbuffer(t.RENDERBUFFER,N),w.depthBuffer){const H=w.depthTexture,ee=H&&H.isDepthTexture?H.type:null,pe=E(w.stencilBuffer,ee),xe=w.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;it(w)?o.renderbufferStorageMultisampleEXT(t.RENDERBUFFER,ze(w),pe,w.width,w.height):O?t.renderbufferStorageMultisample(t.RENDERBUFFER,ze(w),pe,w.width,w.height):t.renderbufferStorage(t.RENDERBUFFER,pe,w.width,w.height),t.framebufferRenderbuffer(t.FRAMEBUFFER,xe,t.RENDERBUFFER,N)}else{const H=w.textures;for(let ee=0;ee<H.length;ee++){const pe=H[ee],xe=s.convert(pe.format,pe.colorSpace),te=s.convert(pe.type),re=M(pe.internalFormat,xe,te,pe.normalized,pe.colorSpace);it(w)?o.renderbufferStorageMultisampleEXT(t.RENDERBUFFER,ze(w),re,w.width,w.height):O?t.renderbufferStorageMultisample(t.RENDERBUFFER,ze(w),re,w.width,w.height):t.renderbufferStorage(t.RENDERBUFFER,re,w.width,w.height)}}t.bindRenderbuffer(t.RENDERBUFFER,null)}function Ve(N,w,O){const H=w.isWebGLCubeRenderTarget===!0;if(n.bindFramebuffer(t.FRAMEBUFFER,N),!(w.depthTexture&&w.depthTexture.isDepthTexture))throw new Error("THREE.WebGLTextures: renderTarget.depthTexture must be an instance of THREE.DepthTexture.");const ee=i.get(w.depthTexture);if(ee.__renderTarget=w,(!ee.__webglTexture||w.depthTexture.image.width!==w.width||w.depthTexture.image.height!==w.height)&&(w.depthTexture.image.width=w.width,w.depthTexture.image.height=w.height,w.depthTexture.needsUpdate=!0),H){if(ee.__webglInit===void 0&&(ee.__webglInit=!0,w.depthTexture.addEventListener("dispose",C)),ee.__webglTexture===void 0){ee.__webglTexture=t.createTexture(),n.bindTexture(t.TEXTURE_CUBE_MAP,ee.__webglTexture),Be(t.TEXTURE_CUBE_MAP,w.depthTexture);const ve=s.convert(w.depthTexture.format),Ie=s.convert(w.depthTexture.type);let ye;w.depthTexture.format===Bi?ye=t.DEPTH_COMPONENT24:w.depthTexture.format===Ur&&(ye=t.DEPTH24_STENCIL8);for(let _e=0;_e<6;_e++)t.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+_e,0,ye,w.width,w.height,0,ve,Ie,null)}}else U(w.depthTexture,0);const pe=ee.__webglTexture,xe=ze(w),te=H?t.TEXTURE_CUBE_MAP_POSITIVE_X+O:t.TEXTURE_2D,re=w.depthTexture.format===Ur?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;if(w.depthTexture.format===Bi)it(w)?o.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,re,te,pe,0,xe):t.framebufferTexture2D(t.FRAMEBUFFER,re,te,pe,0);else if(w.depthTexture.format===Ur)it(w)?o.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,re,te,pe,0,xe):t.framebufferTexture2D(t.FRAMEBUFFER,re,te,pe,0);else throw new Error("THREE.WebGLTextures: Unknown depthTexture format.")}function Xe(N){const w=i.get(N),O=N.isWebGLCubeRenderTarget===!0;if(w.__boundDepthTexture!==N.depthTexture){const H=N.depthTexture;if(w.__depthDisposeCallback&&w.__depthDisposeCallback(),H){const ee=()=>{delete w.__boundDepthTexture,delete w.__depthDisposeCallback,H.removeEventListener("dispose",ee)};H.addEventListener("dispose",ee),w.__depthDisposeCallback=ee}w.__boundDepthTexture=H}if(N.depthTexture&&!w.__autoAllocateDepthBuffer)if(O)for(let H=0;H<6;H++)Ve(w.__webglFramebuffer[H],N,H);else{const H=N.texture.mipmaps;H&&H.length>0?Ve(w.__webglFramebuffer[0],N,0):Ve(w.__webglFramebuffer,N,0)}else if(O){w.__webglDepthbuffer=[];for(let H=0;H<6;H++)if(n.bindFramebuffer(t.FRAMEBUFFER,w.__webglFramebuffer[H]),w.__webglDepthbuffer[H]===void 0)w.__webglDepthbuffer[H]=t.createRenderbuffer(),qe(w.__webglDepthbuffer[H],N,!1);else{const ee=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,pe=w.__webglDepthbuffer[H];t.bindRenderbuffer(t.RENDERBUFFER,pe),t.framebufferRenderbuffer(t.FRAMEBUFFER,ee,t.RENDERBUFFER,pe)}}else{const H=N.texture.mipmaps;if(H&&H.length>0?n.bindFramebuffer(t.FRAMEBUFFER,w.__webglFramebuffer[0]):n.bindFramebuffer(t.FRAMEBUFFER,w.__webglFramebuffer),w.__webglDepthbuffer===void 0)w.__webglDepthbuffer=t.createRenderbuffer(),qe(w.__webglDepthbuffer,N,!1);else{const ee=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,pe=w.__webglDepthbuffer;t.bindRenderbuffer(t.RENDERBUFFER,pe),t.framebufferRenderbuffer(t.FRAMEBUFFER,ee,t.RENDERBUFFER,pe)}}n.bindFramebuffer(t.FRAMEBUFFER,null)}function K(N,w,O){const H=i.get(N);w!==void 0&&ge(H.__webglFramebuffer,N,N.texture,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,0),O!==void 0&&Xe(N)}function me(N){const w=N.texture,O=i.get(N),H=i.get(w);N.addEventListener("dispose",_);const ee=N.textures,pe=N.isWebGLCubeRenderTarget===!0,xe=ee.length>1;if(xe||(H.__webglTexture===void 0&&(H.__webglTexture=t.createTexture()),H.__version=w.version,a.memory.textures++),pe){O.__webglFramebuffer=[];for(let te=0;te<6;te++)if(w.mipmaps&&w.mipmaps.length>0){O.__webglFramebuffer[te]=[];for(let re=0;re<w.mipmaps.length;re++)O.__webglFramebuffer[te][re]=t.createFramebuffer()}else O.__webglFramebuffer[te]=t.createFramebuffer()}else{if(w.mipmaps&&w.mipmaps.length>0){O.__webglFramebuffer=[];for(let te=0;te<w.mipmaps.length;te++)O.__webglFramebuffer[te]=t.createFramebuffer()}else O.__webglFramebuffer=t.createFramebuffer();if(xe)for(let te=0,re=ee.length;te<re;te++){const ve=i.get(ee[te]);ve.__webglTexture===void 0&&(ve.__webglTexture=t.createTexture(),a.memory.textures++)}if(N.samples>0&&it(N)===!1){O.__webglMultisampledFramebuffer=t.createFramebuffer(),O.__webglColorRenderbuffer=[],n.bindFramebuffer(t.FRAMEBUFFER,O.__webglMultisampledFramebuffer);for(let te=0;te<ee.length;te++){const re=ee[te];O.__webglColorRenderbuffer[te]=t.createRenderbuffer(),t.bindRenderbuffer(t.RENDERBUFFER,O.__webglColorRenderbuffer[te]);const ve=s.convert(re.format,re.colorSpace),Ie=s.convert(re.type),ye=M(re.internalFormat,ve,Ie,re.normalized,re.colorSpace,N.isXRRenderTarget===!0),_e=ze(N);t.renderbufferStorageMultisample(t.RENDERBUFFER,_e,ye,N.width,N.height),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+te,t.RENDERBUFFER,O.__webglColorRenderbuffer[te])}t.bindRenderbuffer(t.RENDERBUFFER,null),N.depthBuffer&&(O.__webglDepthRenderbuffer=t.createRenderbuffer(),qe(O.__webglDepthRenderbuffer,N,!0)),n.bindFramebuffer(t.FRAMEBUFFER,null)}}if(pe){n.bindTexture(t.TEXTURE_CUBE_MAP,H.__webglTexture),Be(t.TEXTURE_CUBE_MAP,w);for(let te=0;te<6;te++)if(w.mipmaps&&w.mipmaps.length>0)for(let re=0;re<w.mipmaps.length;re++)ge(O.__webglFramebuffer[te][re],N,w,t.COLOR_ATTACHMENT0,t.TEXTURE_CUBE_MAP_POSITIVE_X+te,re);else ge(O.__webglFramebuffer[te],N,w,t.COLOR_ATTACHMENT0,t.TEXTURE_CUBE_MAP_POSITIVE_X+te,0);d(w)&&x(t.TEXTURE_CUBE_MAP),n.unbindTexture()}else if(xe){for(let te=0,re=ee.length;te<re;te++){const ve=ee[te],Ie=i.get(ve);let ye=t.TEXTURE_2D;(N.isWebGL3DRenderTarget||N.isWebGLArrayRenderTarget)&&(ye=N.isWebGL3DRenderTarget?t.TEXTURE_3D:t.TEXTURE_2D_ARRAY),n.bindTexture(ye,Ie.__webglTexture),Be(ye,ve),ge(O.__webglFramebuffer,N,ve,t.COLOR_ATTACHMENT0+te,ye,0),d(ve)&&x(ye)}n.unbindTexture()}else{let te=t.TEXTURE_2D;if((N.isWebGL3DRenderTarget||N.isWebGLArrayRenderTarget)&&(te=N.isWebGL3DRenderTarget?t.TEXTURE_3D:t.TEXTURE_2D_ARRAY),n.bindTexture(te,H.__webglTexture),Be(te,w),w.mipmaps&&w.mipmaps.length>0)for(let re=0;re<w.mipmaps.length;re++)ge(O.__webglFramebuffer[re],N,w,t.COLOR_ATTACHMENT0,te,re);else ge(O.__webglFramebuffer,N,w,t.COLOR_ATTACHMENT0,te,0);d(w)&&x(te),n.unbindTexture()}N.depthBuffer&&Xe(N)}function he(N){const w=N.textures;for(let O=0,H=w.length;O<H;O++){const ee=w[O];if(d(ee)){const pe=y(N),xe=i.get(ee).__webglTexture;n.bindTexture(pe,xe),x(pe),n.unbindTexture()}}}const je=[],Ee=[];function Ce(N){if(N.samples>0){if(it(N)===!1){const w=N.textures,O=N.width,H=N.height;let ee=t.COLOR_BUFFER_BIT;const pe=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,xe=i.get(N),te=w.length>1;if(te)for(let ve=0;ve<w.length;ve++)n.bindFramebuffer(t.FRAMEBUFFER,xe.__webglMultisampledFramebuffer),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+ve,t.RENDERBUFFER,null),n.bindFramebuffer(t.FRAMEBUFFER,xe.__webglFramebuffer),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0+ve,t.TEXTURE_2D,null,0);n.bindFramebuffer(t.READ_FRAMEBUFFER,xe.__webglMultisampledFramebuffer);const re=N.texture.mipmaps;re&&re.length>0?n.bindFramebuffer(t.DRAW_FRAMEBUFFER,xe.__webglFramebuffer[0]):n.bindFramebuffer(t.DRAW_FRAMEBUFFER,xe.__webglFramebuffer);for(let ve=0;ve<w.length;ve++){if(N.resolveDepthBuffer&&(N.depthBuffer&&(ee|=t.DEPTH_BUFFER_BIT),N.stencilBuffer&&N.resolveStencilBuffer&&(ee|=t.STENCIL_BUFFER_BIT)),te){t.framebufferRenderbuffer(t.READ_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.RENDERBUFFER,xe.__webglColorRenderbuffer[ve]);const Ie=i.get(w[ve]).__webglTexture;t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,Ie,0)}t.blitFramebuffer(0,0,O,H,0,0,O,H,ee,t.NEAREST),l===!0&&(je.length=0,Ee.length=0,je.push(t.COLOR_ATTACHMENT0+ve),N.depthBuffer&&N.resolveDepthBuffer===!1&&(je.push(pe),Ee.push(pe),t.invalidateFramebuffer(t.DRAW_FRAMEBUFFER,Ee)),t.invalidateFramebuffer(t.READ_FRAMEBUFFER,je))}if(n.bindFramebuffer(t.READ_FRAMEBUFFER,null),n.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),te)for(let ve=0;ve<w.length;ve++){n.bindFramebuffer(t.FRAMEBUFFER,xe.__webglMultisampledFramebuffer),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+ve,t.RENDERBUFFER,xe.__webglColorRenderbuffer[ve]);const Ie=i.get(w[ve]).__webglTexture;n.bindFramebuffer(t.FRAMEBUFFER,xe.__webglFramebuffer),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0+ve,t.TEXTURE_2D,Ie,0)}n.bindFramebuffer(t.DRAW_FRAMEBUFFER,xe.__webglMultisampledFramebuffer)}else if(N.depthBuffer&&N.resolveDepthBuffer===!1&&l){const w=N.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;t.invalidateFramebuffer(t.DRAW_FRAMEBUFFER,[w])}}}function ze(N){return Math.min(r.maxSamples,N.samples)}function it(N){const w=i.get(N);return N.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&w.__useRenderToTexture!==!1}function I(N){const w=a.render.frame;h.get(N)!==w&&(h.set(N,w),N.update())}function It(N,w){const O=N.colorSpace,H=N.format,ee=N.type;return N.isCompressedTexture===!0||N.isVideoTexture===!0||O!==$l&&O!==nr&&(st.getTransfer(O)===dt?(H!==Zn||ee!==Fn)&&We("WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):lt("WebGLTextures: Unsupported texture color space:",O)),w}function rt(N){return typeof HTMLImageElement<"u"&&N instanceof HTMLImageElement?(c.width=N.naturalWidth||N.width,c.height=N.naturalHeight||N.height):typeof VideoFrame<"u"&&N instanceof VideoFrame?(c.width=N.displayWidth,c.height=N.displayHeight):(c.width=N.width,c.height=N.height),c}this.allocateTextureUnit=Z,this.resetTextureUnits=V,this.getTextureUnits=G,this.setTextureUnits=k,this.setTexture2D=U,this.setTexture2DArray=q,this.setTexture3D=ne,this.setTextureCube=ce,this.rebindTextures=K,this.setupRenderTarget=me,this.updateRenderTargetMipmap=he,this.updateMultisampleRenderTarget=Ce,this.setupDepthRenderbuffer=Xe,this.setupFrameBufferTexture=ge,this.useMultisampledRTT=it,this.isReversedDepthBuffer=function(){return n.buffers.depth.getReversed()}}function pT(t,e){function n(i,r=nr){let s;const a=st.getTransfer(r);if(i===Fn)return t.UNSIGNED_BYTE;if(i===dh)return t.UNSIGNED_SHORT_4_4_4_4;if(i===fh)return t.UNSIGNED_SHORT_5_5_5_1;if(i===Ux)return t.UNSIGNED_INT_5_9_9_9_REV;if(i===kx)return t.UNSIGNED_INT_10F_11F_11F_REV;if(i===Dx)return t.BYTE;if(i===Ix)return t.SHORT;if(i===Za)return t.UNSIGNED_SHORT;if(i===uh)return t.INT;if(i===vi)return t.UNSIGNED_INT;if(i===fi)return t.FLOAT;if(i===Oi)return t.HALF_FLOAT;if(i===Fx)return t.ALPHA;if(i===Ox)return t.RGB;if(i===Zn)return t.RGBA;if(i===Bi)return t.DEPTH_COMPONENT;if(i===Ur)return t.DEPTH_STENCIL;if(i===Bx)return t.RED;if(i===hh)return t.RED_INTEGER;if(i===Wr)return t.RG;if(i===ph)return t.RG_INTEGER;if(i===mh)return t.RGBA_INTEGER;if(i===ml||i===gl||i===xl||i===vl)if(a===dt)if(s=e.get("WEBGL_compressed_texture_s3tc_srgb"),s!==null){if(i===ml)return s.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(i===gl)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(i===xl)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(i===vl)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(s=e.get("WEBGL_compressed_texture_s3tc"),s!==null){if(i===ml)return s.COMPRESSED_RGB_S3TC_DXT1_EXT;if(i===gl)return s.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(i===xl)return s.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(i===vl)return s.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(i===Pd||i===Ld||i===Dd||i===Id)if(s=e.get("WEBGL_compressed_texture_pvrtc"),s!==null){if(i===Pd)return s.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(i===Ld)return s.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(i===Dd)return s.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(i===Id)return s.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(i===Ud||i===kd||i===Fd||i===Od||i===Bd||i===jl||i===zd)if(s=e.get("WEBGL_compressed_texture_etc"),s!==null){if(i===Ud||i===kd)return a===dt?s.COMPRESSED_SRGB8_ETC2:s.COMPRESSED_RGB8_ETC2;if(i===Fd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:s.COMPRESSED_RGBA8_ETC2_EAC;if(i===Od)return s.COMPRESSED_R11_EAC;if(i===Bd)return s.COMPRESSED_SIGNED_R11_EAC;if(i===jl)return s.COMPRESSED_RG11_EAC;if(i===zd)return s.COMPRESSED_SIGNED_RG11_EAC}else return null;if(i===Vd||i===Hd||i===Gd||i===Wd||i===jd||i===Xd||i===$d||i===qd||i===Yd||i===Kd||i===Zd||i===Qd||i===Jd||i===ef)if(s=e.get("WEBGL_compressed_texture_astc"),s!==null){if(i===Vd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:s.COMPRESSED_RGBA_ASTC_4x4_KHR;if(i===Hd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:s.COMPRESSED_RGBA_ASTC_5x4_KHR;if(i===Gd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:s.COMPRESSED_RGBA_ASTC_5x5_KHR;if(i===Wd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:s.COMPRESSED_RGBA_ASTC_6x5_KHR;if(i===jd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:s.COMPRESSED_RGBA_ASTC_6x6_KHR;if(i===Xd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:s.COMPRESSED_RGBA_ASTC_8x5_KHR;if(i===$d)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:s.COMPRESSED_RGBA_ASTC_8x6_KHR;if(i===qd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:s.COMPRESSED_RGBA_ASTC_8x8_KHR;if(i===Yd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:s.COMPRESSED_RGBA_ASTC_10x5_KHR;if(i===Kd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:s.COMPRESSED_RGBA_ASTC_10x6_KHR;if(i===Zd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:s.COMPRESSED_RGBA_ASTC_10x8_KHR;if(i===Qd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:s.COMPRESSED_RGBA_ASTC_10x10_KHR;if(i===Jd)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:s.COMPRESSED_RGBA_ASTC_12x10_KHR;if(i===ef)return a===dt?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:s.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(i===tf||i===nf||i===rf)if(s=e.get("EXT_texture_compression_bptc"),s!==null){if(i===tf)return a===dt?s.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:s.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(i===nf)return s.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(i===rf)return s.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(i===sf||i===af||i===Xl||i===of)if(s=e.get("EXT_texture_compression_rgtc"),s!==null){if(i===sf)return s.COMPRESSED_RED_RGTC1_EXT;if(i===af)return s.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(i===Xl)return s.COMPRESSED_RED_GREEN_RGTC2_EXT;if(i===of)return s.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return i===Qa?t.UNSIGNED_INT_24_8:t[i]!==void 0?t[i]:null}return{convert:n}}const mT=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,gT=`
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

}`;class xT{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,n){if(this.texture===null){const i=new Yx(e.texture);(e.depthNear!==n.depthNear||e.depthFar!==n.depthFar)&&(this.depthNear=e.depthNear,this.depthFar=e.depthFar),this.texture=i}}getMesh(e){if(this.texture!==null&&this.mesh===null){const n=e.cameras[0].viewport,i=new _i({vertexShader:mT,fragmentShader:gT,uniforms:{depthColor:{value:this.texture},depthWidth:{value:n.z},depthHeight:{value:n.w}}});this.mesh=new zn(new xc(20,20),i)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class vT extends Yr{constructor(e,n){super();const i=this;let r=null,s=1,a=null,o="local-floor",l=1,c=null,h=null,f=null,u=null,p=null,g=null;const S=typeof XRWebGLBinding<"u",v=new xT,d={},x=n.getContextAttributes();let y=null,M=null;const E=[],b=[],C=new at;let _=null;const R=new kn;R.viewport=new At;const L=new kn;L.viewport=new At;const T=[R,L],D=new A1;let V=null,G=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(Q){let se=E[Q];return se===void 0&&(se=new iu,E[Q]=se),se.getTargetRaySpace()},this.getControllerGrip=function(Q){let se=E[Q];return se===void 0&&(se=new iu,E[Q]=se),se.getGripSpace()},this.getHand=function(Q){let se=E[Q];return se===void 0&&(se=new iu,E[Q]=se),se.getHandSpace()};function k(Q){const se=b.indexOf(Q.inputSource);if(se===-1)return;const ae=E[se];ae!==void 0&&(ae.update(Q.inputSource,Q.frame,c||a),ae.dispatchEvent({type:Q.type,data:Q.inputSource}))}function Z(){r.removeEventListener("select",k),r.removeEventListener("selectstart",k),r.removeEventListener("selectend",k),r.removeEventListener("squeeze",k),r.removeEventListener("squeezestart",k),r.removeEventListener("squeezeend",k),r.removeEventListener("end",Z),r.removeEventListener("inputsourceschange",B);for(let Q=0;Q<E.length;Q++){const se=b[Q];se!==null&&(b[Q]=null,E[Q].disconnect(se))}V=null,G=null,v.reset();for(const Q in d)delete d[Q];e.setRenderTarget(y),p=null,u=null,f=null,r=null,M=null,Be.stop(),i.isPresenting=!1,e.setPixelRatio(_),e.setSize(C.width,C.height,!1),i.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(Q){s=Q,i.isPresenting===!0&&We("WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(Q){o=Q,i.isPresenting===!0&&We("WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return c||a},this.setReferenceSpace=function(Q){c=Q},this.getBaseLayer=function(){return u!==null?u:p},this.getBinding=function(){return f===null&&S&&(f=new XRWebGLBinding(r,n)),f},this.getFrame=function(){return g},this.getSession=function(){return r},this.setSession=async function(Q){if(r=Q,r!==null){if(y=e.getRenderTarget(),r.addEventListener("select",k),r.addEventListener("selectstart",k),r.addEventListener("selectend",k),r.addEventListener("squeeze",k),r.addEventListener("squeezestart",k),r.addEventListener("squeezeend",k),r.addEventListener("end",Z),r.addEventListener("inputsourceschange",B),x.xrCompatible!==!0&&await n.makeXRCompatible(),_=e.getPixelRatio(),e.getSize(C),S&&"createProjectionLayer"in XRWebGLBinding.prototype){let ae=null,fe=null,Ae=null;x.depth&&(Ae=x.stencil?n.DEPTH24_STENCIL8:n.DEPTH_COMPONENT24,ae=x.stencil?Ur:Bi,fe=x.stencil?Qa:vi);const ge={colorFormat:n.RGBA8,depthFormat:Ae,scaleFactor:s};f=this.getBinding(),u=f.createProjectionLayer(ge),r.updateRenderState({layers:[u]}),e.setPixelRatio(1),e.setSize(u.textureWidth,u.textureHeight,!1),M=new xi(u.textureWidth,u.textureHeight,{format:Zn,type:Fn,depthTexture:new js(u.textureWidth,u.textureHeight,fe,void 0,void 0,void 0,void 0,void 0,void 0,ae),stencilBuffer:x.stencil,colorSpace:e.outputColorSpace,samples:x.antialias?4:0,resolveDepthBuffer:u.ignoreDepthValues===!1,resolveStencilBuffer:u.ignoreDepthValues===!1})}else{const ae={antialias:x.antialias,alpha:!0,depth:x.depth,stencil:x.stencil,framebufferScaleFactor:s};p=new XRWebGLLayer(r,n,ae),r.updateRenderState({baseLayer:p}),e.setPixelRatio(1),e.setSize(p.framebufferWidth,p.framebufferHeight,!1),M=new xi(p.framebufferWidth,p.framebufferHeight,{format:Zn,type:Fn,colorSpace:e.outputColorSpace,stencilBuffer:x.stencil,resolveDepthBuffer:p.ignoreDepthValues===!1,resolveStencilBuffer:p.ignoreDepthValues===!1})}M.isXRRenderTarget=!0,this.setFoveation(l),c=null,a=await r.requestReferenceSpace(o),Be.setContext(r),Be.start(),i.isPresenting=!0,i.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(r!==null)return r.environmentBlendMode},this.getDepthTexture=function(){return v.getDepthTexture()};function B(Q){for(let se=0;se<Q.removed.length;se++){const ae=Q.removed[se],fe=b.indexOf(ae);fe>=0&&(b[fe]=null,E[fe].disconnect(ae))}for(let se=0;se<Q.added.length;se++){const ae=Q.added[se];let fe=b.indexOf(ae);if(fe===-1){for(let ge=0;ge<E.length;ge++)if(ge>=b.length){b.push(ae),fe=ge;break}else if(b[ge]===null){b[ge]=ae,fe=ge;break}if(fe===-1)break}const Ae=E[fe];Ae&&Ae.connect(ae)}}const U=new z,q=new z;function ne(Q,se,ae){U.setFromMatrixPosition(se.matrixWorld),q.setFromMatrixPosition(ae.matrixWorld);const fe=U.distanceTo(q),Ae=se.projectionMatrix.elements,ge=ae.projectionMatrix.elements,qe=Ae[14]/(Ae[10]-1),Ve=Ae[14]/(Ae[10]+1),Xe=(Ae[9]+1)/Ae[5],K=(Ae[9]-1)/Ae[5],me=(Ae[8]-1)/Ae[0],he=(ge[8]+1)/ge[0],je=qe*me,Ee=qe*he,Ce=fe/(-me+he),ze=Ce*-me;if(se.matrixWorld.decompose(Q.position,Q.quaternion,Q.scale),Q.translateX(ze),Q.translateZ(Ce),Q.matrixWorld.compose(Q.position,Q.quaternion,Q.scale),Q.matrixWorldInverse.copy(Q.matrixWorld).invert(),Ae[10]===-1)Q.projectionMatrix.copy(se.projectionMatrix),Q.projectionMatrixInverse.copy(se.projectionMatrixInverse);else{const it=qe+Ce,I=Ve+Ce,It=je-ze,rt=Ee+(fe-ze),N=Xe*Ve/I*it,w=K*Ve/I*it;Q.projectionMatrix.makePerspective(It,rt,N,w,it,I),Q.projectionMatrixInverse.copy(Q.projectionMatrix).invert()}}function ce(Q,se){se===null?Q.matrixWorld.copy(Q.matrix):Q.matrixWorld.multiplyMatrices(se.matrixWorld,Q.matrix),Q.matrixWorldInverse.copy(Q.matrixWorld).invert()}this.updateCamera=function(Q){if(r===null)return;let se=Q.near,ae=Q.far;v.texture!==null&&(v.depthNear>0&&(se=v.depthNear),v.depthFar>0&&(ae=v.depthFar)),D.near=L.near=R.near=se,D.far=L.far=R.far=ae,(V!==D.near||G!==D.far)&&(r.updateRenderState({depthNear:D.near,depthFar:D.far}),V=D.near,G=D.far),D.layers.mask=Q.layers.mask|6,R.layers.mask=D.layers.mask&-5,L.layers.mask=D.layers.mask&-3;const fe=Q.parent,Ae=D.cameras;ce(D,fe);for(let ge=0;ge<Ae.length;ge++)ce(Ae[ge],fe);Ae.length===2?ne(D,R,L):D.projectionMatrix.copy(R.projectionMatrix),ue(Q,D,fe)};function ue(Q,se,ae){ae===null?Q.matrix.copy(se.matrixWorld):(Q.matrix.copy(ae.matrixWorld),Q.matrix.invert(),Q.matrix.multiply(se.matrixWorld)),Q.matrix.decompose(Q.position,Q.quaternion,Q.scale),Q.updateMatrixWorld(!0),Q.projectionMatrix.copy(se.projectionMatrix),Q.projectionMatrixInverse.copy(se.projectionMatrixInverse),Q.isPerspectiveCamera&&(Q.fov=Ja*2*Math.atan(1/Q.projectionMatrix.elements[5]),Q.zoom=1)}this.getCamera=function(){return D},this.getFoveation=function(){if(!(u===null&&p===null))return l},this.setFoveation=function(Q){l=Q,u!==null&&(u.fixedFoveation=Q),p!==null&&p.fixedFoveation!==void 0&&(p.fixedFoveation=Q)},this.hasDepthSensing=function(){return v.texture!==null},this.getDepthSensingMesh=function(){return v.getMesh(D)},this.getCameraTexture=function(Q){return d[Q]};let Le=null;function Ye(Q,se){if(h=se.getViewerPose(c||a),g=se,h!==null){const ae=h.views;p!==null&&(e.setRenderTargetFramebuffer(M,p.framebuffer),e.setRenderTarget(M));let fe=!1;ae.length!==D.cameras.length&&(D.cameras.length=0,fe=!0);for(let Ve=0;Ve<ae.length;Ve++){const Xe=ae[Ve];let K=null;if(p!==null)K=p.getViewport(Xe);else{const he=f.getViewSubImage(u,Xe);K=he.viewport,Ve===0&&(e.setRenderTargetTextures(M,he.colorTexture,he.depthStencilTexture),e.setRenderTarget(M))}let me=T[Ve];me===void 0&&(me=new kn,me.layers.enable(Ve),me.viewport=new At,T[Ve]=me),me.matrix.fromArray(Xe.transform.matrix),me.matrix.decompose(me.position,me.quaternion,me.scale),me.projectionMatrix.fromArray(Xe.projectionMatrix),me.projectionMatrixInverse.copy(me.projectionMatrix).invert(),me.viewport.set(K.x,K.y,K.width,K.height),Ve===0&&(D.matrix.copy(me.matrix),D.matrix.decompose(D.position,D.quaternion,D.scale)),fe===!0&&D.cameras.push(me)}const Ae=r.enabledFeatures;if(Ae&&Ae.includes("depth-sensing")&&r.depthUsage=="gpu-optimized"&&S){f=i.getBinding();const Ve=f.getDepthInformation(ae[0]);Ve&&Ve.isValid&&Ve.texture&&v.init(Ve,r.renderState)}if(Ae&&Ae.includes("camera-access")&&S){e.state.unbindTexture(),f=i.getBinding();for(let Ve=0;Ve<ae.length;Ve++){const Xe=ae[Ve].camera;if(Xe){let K=d[Xe];K||(K=new Yx,d[Xe]=K);const me=f.getCameraImage(Xe);K.sourceTexture=me}}}}for(let ae=0;ae<E.length;ae++){const fe=b[ae],Ae=E[ae];fe!==null&&Ae!==void 0&&Ae.update(fe,se,c||a)}Le&&Le(Q,se),se.detectedPlanes&&i.dispatchEvent({type:"planesdetected",data:se}),g=null}const Be=new Jx;Be.setAnimationLoop(Ye),this.setAnimationLoop=function(Q){Le=Q},this.dispose=function(){}}}const _T=new Pt,av=new $e;av.set(-1,0,0,0,1,0,0,0,1);function yT(t,e){function n(v,d){v.matrixAutoUpdate===!0&&v.updateMatrix(),d.value.copy(v.matrix)}function i(v,d){d.color.getRGB(v.fogColor.value,Kx(t)),d.isFog?(v.fogNear.value=d.near,v.fogFar.value=d.far):d.isFogExp2&&(v.fogDensity.value=d.density)}function r(v,d,x,y,M){d.isNodeMaterial?d.uniformsNeedUpdate=!1:d.isMeshBasicMaterial?s(v,d):d.isMeshLambertMaterial?(s(v,d),d.envMap&&(v.envMapIntensity.value=d.envMapIntensity)):d.isMeshToonMaterial?(s(v,d),f(v,d)):d.isMeshPhongMaterial?(s(v,d),h(v,d),d.envMap&&(v.envMapIntensity.value=d.envMapIntensity)):d.isMeshStandardMaterial?(s(v,d),u(v,d),d.isMeshPhysicalMaterial&&p(v,d,M)):d.isMeshMatcapMaterial?(s(v,d),g(v,d)):d.isMeshDepthMaterial?s(v,d):d.isMeshDistanceMaterial?(s(v,d),S(v,d)):d.isMeshNormalMaterial?s(v,d):d.isLineBasicMaterial?(a(v,d),d.isLineDashedMaterial&&o(v,d)):d.isPointsMaterial?l(v,d,x,y):d.isSpriteMaterial?c(v,d):d.isShadowMaterial?(v.color.value.copy(d.color),v.opacity.value=d.opacity):d.isShaderMaterial&&(d.uniformsNeedUpdate=!1)}function s(v,d){v.opacity.value=d.opacity,d.color&&v.diffuse.value.copy(d.color),d.emissive&&v.emissive.value.copy(d.emissive).multiplyScalar(d.emissiveIntensity),d.map&&(v.map.value=d.map,n(d.map,v.mapTransform)),d.alphaMap&&(v.alphaMap.value=d.alphaMap,n(d.alphaMap,v.alphaMapTransform)),d.bumpMap&&(v.bumpMap.value=d.bumpMap,n(d.bumpMap,v.bumpMapTransform),v.bumpScale.value=d.bumpScale,d.side===gn&&(v.bumpScale.value*=-1)),d.normalMap&&(v.normalMap.value=d.normalMap,n(d.normalMap,v.normalMapTransform),v.normalScale.value.copy(d.normalScale),d.side===gn&&v.normalScale.value.negate()),d.displacementMap&&(v.displacementMap.value=d.displacementMap,n(d.displacementMap,v.displacementMapTransform),v.displacementScale.value=d.displacementScale,v.displacementBias.value=d.displacementBias),d.emissiveMap&&(v.emissiveMap.value=d.emissiveMap,n(d.emissiveMap,v.emissiveMapTransform)),d.specularMap&&(v.specularMap.value=d.specularMap,n(d.specularMap,v.specularMapTransform)),d.alphaTest>0&&(v.alphaTest.value=d.alphaTest);const x=e.get(d),y=x.envMap,M=x.envMapRotation;y&&(v.envMap.value=y,v.envMapRotation.value.setFromMatrix4(_T.makeRotationFromEuler(M)).transpose(),y.isCubeTexture&&y.isRenderTargetTexture===!1&&v.envMapRotation.value.premultiply(av),v.reflectivity.value=d.reflectivity,v.ior.value=d.ior,v.refractionRatio.value=d.refractionRatio),d.lightMap&&(v.lightMap.value=d.lightMap,v.lightMapIntensity.value=d.lightMapIntensity,n(d.lightMap,v.lightMapTransform)),d.aoMap&&(v.aoMap.value=d.aoMap,v.aoMapIntensity.value=d.aoMapIntensity,n(d.aoMap,v.aoMapTransform))}function a(v,d){v.diffuse.value.copy(d.color),v.opacity.value=d.opacity,d.map&&(v.map.value=d.map,n(d.map,v.mapTransform))}function o(v,d){v.dashSize.value=d.dashSize,v.totalSize.value=d.dashSize+d.gapSize,v.scale.value=d.scale}function l(v,d,x,y){v.diffuse.value.copy(d.color),v.opacity.value=d.opacity,v.size.value=d.size*x,v.scale.value=y*.5,d.map&&(v.map.value=d.map,n(d.map,v.uvTransform)),d.alphaMap&&(v.alphaMap.value=d.alphaMap,n(d.alphaMap,v.alphaMapTransform)),d.alphaTest>0&&(v.alphaTest.value=d.alphaTest)}function c(v,d){v.diffuse.value.copy(d.color),v.opacity.value=d.opacity,v.rotation.value=d.rotation,d.map&&(v.map.value=d.map,n(d.map,v.mapTransform)),d.alphaMap&&(v.alphaMap.value=d.alphaMap,n(d.alphaMap,v.alphaMapTransform)),d.alphaTest>0&&(v.alphaTest.value=d.alphaTest)}function h(v,d){v.specular.value.copy(d.specular),v.shininess.value=Math.max(d.shininess,1e-4)}function f(v,d){d.gradientMap&&(v.gradientMap.value=d.gradientMap)}function u(v,d){v.metalness.value=d.metalness,d.metalnessMap&&(v.metalnessMap.value=d.metalnessMap,n(d.metalnessMap,v.metalnessMapTransform)),v.roughness.value=d.roughness,d.roughnessMap&&(v.roughnessMap.value=d.roughnessMap,n(d.roughnessMap,v.roughnessMapTransform)),d.envMap&&(v.envMapIntensity.value=d.envMapIntensity)}function p(v,d,x){v.ior.value=d.ior,d.sheen>0&&(v.sheenColor.value.copy(d.sheenColor).multiplyScalar(d.sheen),v.sheenRoughness.value=d.sheenRoughness,d.sheenColorMap&&(v.sheenColorMap.value=d.sheenColorMap,n(d.sheenColorMap,v.sheenColorMapTransform)),d.sheenRoughnessMap&&(v.sheenRoughnessMap.value=d.sheenRoughnessMap,n(d.sheenRoughnessMap,v.sheenRoughnessMapTransform))),d.clearcoat>0&&(v.clearcoat.value=d.clearcoat,v.clearcoatRoughness.value=d.clearcoatRoughness,d.clearcoatMap&&(v.clearcoatMap.value=d.clearcoatMap,n(d.clearcoatMap,v.clearcoatMapTransform)),d.clearcoatRoughnessMap&&(v.clearcoatRoughnessMap.value=d.clearcoatRoughnessMap,n(d.clearcoatRoughnessMap,v.clearcoatRoughnessMapTransform)),d.clearcoatNormalMap&&(v.clearcoatNormalMap.value=d.clearcoatNormalMap,n(d.clearcoatNormalMap,v.clearcoatNormalMapTransform),v.clearcoatNormalScale.value.copy(d.clearcoatNormalScale),d.side===gn&&v.clearcoatNormalScale.value.negate())),d.dispersion>0&&(v.dispersion.value=d.dispersion),d.iridescence>0&&(v.iridescence.value=d.iridescence,v.iridescenceIOR.value=d.iridescenceIOR,v.iridescenceThicknessMinimum.value=d.iridescenceThicknessRange[0],v.iridescenceThicknessMaximum.value=d.iridescenceThicknessRange[1],d.iridescenceMap&&(v.iridescenceMap.value=d.iridescenceMap,n(d.iridescenceMap,v.iridescenceMapTransform)),d.iridescenceThicknessMap&&(v.iridescenceThicknessMap.value=d.iridescenceThicknessMap,n(d.iridescenceThicknessMap,v.iridescenceThicknessMapTransform))),d.transmission>0&&(v.transmission.value=d.transmission,v.transmissionSamplerMap.value=x.texture,v.transmissionSamplerSize.value.set(x.width,x.height),d.transmissionMap&&(v.transmissionMap.value=d.transmissionMap,n(d.transmissionMap,v.transmissionMapTransform)),v.thickness.value=d.thickness,d.thicknessMap&&(v.thicknessMap.value=d.thicknessMap,n(d.thicknessMap,v.thicknessMapTransform)),v.attenuationDistance.value=d.attenuationDistance,v.attenuationColor.value.copy(d.attenuationColor)),d.anisotropy>0&&(v.anisotropyVector.value.set(d.anisotropy*Math.cos(d.anisotropyRotation),d.anisotropy*Math.sin(d.anisotropyRotation)),d.anisotropyMap&&(v.anisotropyMap.value=d.anisotropyMap,n(d.anisotropyMap,v.anisotropyMapTransform))),v.specularIntensity.value=d.specularIntensity,v.specularColor.value.copy(d.specularColor),d.specularColorMap&&(v.specularColorMap.value=d.specularColorMap,n(d.specularColorMap,v.specularColorMapTransform)),d.specularIntensityMap&&(v.specularIntensityMap.value=d.specularIntensityMap,n(d.specularIntensityMap,v.specularIntensityMapTransform))}function g(v,d){d.matcap&&(v.matcap.value=d.matcap)}function S(v,d){const x=e.get(d).light;v.referencePosition.value.setFromMatrixPosition(x.matrixWorld),v.nearDistance.value=x.shadow.camera.near,v.farDistance.value=x.shadow.camera.far}return{refreshFogUniforms:i,refreshMaterialUniforms:r}}function ST(t,e,n,i){let r={},s={},a=[];const o=t.getParameter(t.MAX_UNIFORM_BUFFER_BINDINGS);function l(M,E){const b=E.program;i.uniformBlockBinding(M,b)}function c(M,E){let b=r[M.id];b===void 0&&(v(M),b=h(M),r[M.id]=b,M.addEventListener("dispose",x));const C=E.program;i.updateUBOMapping(M,C);const _=e.render.frame;s[M.id]!==_&&(u(M),s[M.id]=_)}function h(M){const E=f();M.__bindingPointIndex=E;const b=t.createBuffer(),C=M.__size,_=M.usage;return t.bindBuffer(t.UNIFORM_BUFFER,b),t.bufferData(t.UNIFORM_BUFFER,C,_),t.bindBuffer(t.UNIFORM_BUFFER,null),t.bindBufferBase(t.UNIFORM_BUFFER,E,b),b}function f(){for(let M=0;M<o;M++)if(a.indexOf(M)===-1)return a.push(M),M;return lt("WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function u(M){const E=r[M.id],b=M.uniforms,C=M.__cache;t.bindBuffer(t.UNIFORM_BUFFER,E);for(let _=0,R=b.length;_<R;_++){const L=b[_];if(Array.isArray(L))for(let T=0,D=L.length;T<D;T++)p(L[T],_,T,C);else p(L,_,0,C)}t.bindBuffer(t.UNIFORM_BUFFER,null)}function p(M,E,b,C){if(S(M,E,b,C)===!0){const _=M.__offset,R=M.value;if(Array.isArray(R)){let L=0;for(let T=0;T<R.length;T++){const D=R[T],V=d(D);g(D,M.__data,L),typeof D!="number"&&typeof D!="boolean"&&!D.isMatrix3&&!ArrayBuffer.isView(D)&&(L+=V.storage/Float32Array.BYTES_PER_ELEMENT)}}else g(R,M.__data,0);t.bufferSubData(t.UNIFORM_BUFFER,_,M.__data)}}function g(M,E,b){typeof M=="number"||typeof M=="boolean"?E[0]=M:M.isMatrix3?(E[0]=M.elements[0],E[1]=M.elements[1],E[2]=M.elements[2],E[3]=0,E[4]=M.elements[3],E[5]=M.elements[4],E[6]=M.elements[5],E[7]=0,E[8]=M.elements[6],E[9]=M.elements[7],E[10]=M.elements[8],E[11]=0):ArrayBuffer.isView(M)?E.set(new M.constructor(M.buffer,M.byteOffset,E.length)):M.toArray(E,b)}function S(M,E,b,C){const _=M.value,R=E+"_"+b;if(C[R]===void 0)return typeof _=="number"||typeof _=="boolean"?C[R]=_:ArrayBuffer.isView(_)?C[R]=_.slice():C[R]=_.clone(),!0;{const L=C[R];if(typeof _=="number"||typeof _=="boolean"){if(L!==_)return C[R]=_,!0}else{if(ArrayBuffer.isView(_))return!0;if(L.equals(_)===!1)return L.copy(_),!0}}return!1}function v(M){const E=M.uniforms;let b=0;const C=16;for(let R=0,L=E.length;R<L;R++){const T=Array.isArray(E[R])?E[R]:[E[R]];for(let D=0,V=T.length;D<V;D++){const G=T[D],k=Array.isArray(G.value)?G.value:[G.value];for(let Z=0,B=k.length;Z<B;Z++){const U=k[Z],q=d(U),ne=b%C,ce=ne%q.boundary,ue=ne+ce;b+=ce,ue!==0&&C-ue<q.storage&&(b+=C-ue),G.__data=new Float32Array(q.storage/Float32Array.BYTES_PER_ELEMENT),G.__offset=b,b+=q.storage}}}const _=b%C;return _>0&&(b+=C-_),M.__size=b,M.__cache={},this}function d(M){const E={boundary:0,storage:0};return typeof M=="number"||typeof M=="boolean"?(E.boundary=4,E.storage=4):M.isVector2?(E.boundary=8,E.storage=8):M.isVector3||M.isColor?(E.boundary=16,E.storage=12):M.isVector4?(E.boundary=16,E.storage=16):M.isMatrix3?(E.boundary=48,E.storage=48):M.isMatrix4?(E.boundary=64,E.storage=64):M.isTexture?We("WebGLRenderer: Texture samplers can not be part of an uniforms group."):ArrayBuffer.isView(M)?(E.boundary=16,E.storage=M.byteLength):We("WebGLRenderer: Unsupported uniform value type.",M),E}function x(M){const E=M.target;E.removeEventListener("dispose",x);const b=a.indexOf(E.__bindingPointIndex);a.splice(b,1),t.deleteBuffer(r[E.id]),delete r[E.id],delete s[E.id]}function y(){for(const M in r)t.deleteBuffer(r[M]);a=[],r={},s={}}return{bind:l,update:c,dispose:y}}const MT=new Uint16Array([12469,15057,12620,14925,13266,14620,13807,14376,14323,13990,14545,13625,14713,13328,14840,12882,14931,12528,14996,12233,15039,11829,15066,11525,15080,11295,15085,10976,15082,10705,15073,10495,13880,14564,13898,14542,13977,14430,14158,14124,14393,13732,14556,13410,14702,12996,14814,12596,14891,12291,14937,11834,14957,11489,14958,11194,14943,10803,14921,10506,14893,10278,14858,9960,14484,14039,14487,14025,14499,13941,14524,13740,14574,13468,14654,13106,14743,12678,14818,12344,14867,11893,14889,11509,14893,11180,14881,10751,14852,10428,14812,10128,14765,9754,14712,9466,14764,13480,14764,13475,14766,13440,14766,13347,14769,13070,14786,12713,14816,12387,14844,11957,14860,11549,14868,11215,14855,10751,14825,10403,14782,10044,14729,9651,14666,9352,14599,9029,14967,12835,14966,12831,14963,12804,14954,12723,14936,12564,14917,12347,14900,11958,14886,11569,14878,11247,14859,10765,14828,10401,14784,10011,14727,9600,14660,9289,14586,8893,14508,8533,15111,12234,15110,12234,15104,12216,15092,12156,15067,12010,15028,11776,14981,11500,14942,11205,14902,10752,14861,10393,14812,9991,14752,9570,14682,9252,14603,8808,14519,8445,14431,8145,15209,11449,15208,11451,15202,11451,15190,11438,15163,11384,15117,11274,15055,10979,14994,10648,14932,10343,14871,9936,14803,9532,14729,9218,14645,8742,14556,8381,14461,8020,14365,7603,15273,10603,15272,10607,15267,10619,15256,10631,15231,10614,15182,10535,15118,10389,15042,10167,14963,9787,14883,9447,14800,9115,14710,8665,14615,8318,14514,7911,14411,7507,14279,7198,15314,9675,15313,9683,15309,9712,15298,9759,15277,9797,15229,9773,15166,9668,15084,9487,14995,9274,14898,8910,14800,8539,14697,8234,14590,7790,14479,7409,14367,7067,14178,6621,15337,8619,15337,8631,15333,8677,15325,8769,15305,8871,15264,8940,15202,8909,15119,8775,15022,8565,14916,8328,14804,8009,14688,7614,14569,7287,14448,6888,14321,6483,14088,6171,15350,7402,15350,7419,15347,7480,15340,7613,15322,7804,15287,7973,15229,8057,15148,8012,15046,7846,14933,7611,14810,7357,14682,7069,14552,6656,14421,6316,14251,5948,14007,5528,15356,5942,15356,5977,15353,6119,15348,6294,15332,6551,15302,6824,15249,7044,15171,7122,15070,7050,14949,6861,14818,6611,14679,6349,14538,6067,14398,5651,14189,5311,13935,4958,15359,4123,15359,4153,15356,4296,15353,4646,15338,5160,15311,5508,15263,5829,15188,6042,15088,6094,14966,6001,14826,5796,14678,5543,14527,5287,14377,4985,14133,4586,13869,4257,15360,1563,15360,1642,15358,2076,15354,2636,15341,3350,15317,4019,15273,4429,15203,4732,15105,4911,14981,4932,14836,4818,14679,4621,14517,4386,14359,4156,14083,3795,13808,3437,15360,122,15360,137,15358,285,15355,636,15344,1274,15322,2177,15281,2765,15215,3223,15120,3451,14995,3569,14846,3567,14681,3466,14511,3305,14344,3121,14037,2800,13753,2467,15360,0,15360,1,15359,21,15355,89,15346,253,15325,479,15287,796,15225,1148,15133,1492,15008,1749,14856,1882,14685,1886,14506,1783,14324,1608,13996,1398,13702,1183]);let oi=null;function wT(){return oi===null&&(oi=new p1(MT,16,16,Wr,Oi),oi.name="DFG_LUT",oi.minFilter=Jt,oi.magFilter=Jt,oi.wrapS=Ni,oi.wrapT=Ni,oi.generateMipmaps=!1,oi.needsUpdate=!0),oi}class ET{constructor(e={}){const{canvas:n=NS(),context:i=null,depth:r=!0,stencil:s=!1,alpha:a=!1,antialias:o=!1,premultipliedAlpha:l=!0,preserveDrawingBuffer:c=!1,powerPreference:h="default",failIfMajorPerformanceCaveat:f=!1,reversedDepthBuffer:u=!1,outputBufferType:p=Fn}=e;this.isWebGLRenderer=!0;let g;if(i!==null){if(typeof WebGLRenderingContext<"u"&&i instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");g=i.getContextAttributes().alpha}else g=a;const S=p,v=new Set([mh,ph,hh]),d=new Set([Fn,vi,Za,Qa,dh,fh]),x=new Uint32Array(4),y=new Int32Array(4),M=new z;let E=null,b=null;const C=[],_=[];let R=null;this.domElement=n,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=gi,this.toneMappingExposure=1,this.transmissionResolutionScale=1;const L=this;let T=!1,D=null,V=null,G=null,k=null;this._outputColorSpace=Dn;let Z=0,B=0,U=null,q=-1,ne=null;const ce=new At,ue=new At;let Le=null;const Ye=new Je(0);let Be=0,Q=n.width,se=n.height,ae=1,fe=null,Ae=null;const ge=new At(0,0,Q,se),qe=new At(0,0,Q,se);let Ve=!1;const Xe=new $x;let K=!1,me=!1;const he=new Pt,je=new z,Ee=new At,Ce={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let ze=!1;function it(){return U===null?ae:1}let I=i;function It(A,F){return n.getContext(A,F)}try{const A={alpha:!0,depth:r,stencil:s,antialias:o,premultipliedAlpha:l,preserveDrawingBuffer:c,powerPreference:h,failIfMajorPerformanceCaveat:f};if("setAttribute"in n&&n.setAttribute("data-engine",`three.js r${ch}`),n.addEventListener("webglcontextlost",ut,!1),n.addEventListener("webglcontextrestored",et,!1),n.addEventListener("webglcontextcreationerror",Nn,!1),I===null){const F="webgl2";if(I=It(F,A),I===null)throw It(F)?new Error("THREE.WebGLRenderer: Error creating WebGL context with your selected attributes."):new Error("THREE.WebGLRenderer: Error creating WebGL context.")}}catch(A){throw lt("WebGLRenderer: "+A.message),A}let rt,N,w,O,H,ee,pe,xe,te,re,ve,Ie,ye,_e,Fe,He,ie,P,J,$,oe,Se,le;function De(){rt=new wE(I),rt.init(),oe=new pT(I,rt),N=new mE(I,rt,e,oe),w=new fT(I,rt),N.reversedDepthBuffer&&u&&w.buffers.depth.setReversed(!0),V=I.createFramebuffer(),G=I.createFramebuffer(),k=I.createFramebuffer(),O=new TE(I),H=new Qb,ee=new hT(I,rt,w,H,N,oe,O),pe=new ME(L),xe=new N1(I),Se=new hE(I,xe),te=new EE(I,xe,O,Se),re=new CE(I,te,xe,Se,O),P=new AE(I,N,ee),Fe=new gE(H),ve=new Zb(L,pe,rt,N,Se,Fe),Ie=new yT(L,H),ye=new eT,_e=new aT(rt),ie=new fE(L,pe,w,re,g,l),He=new dT(L,re,N),le=new ST(I,O,N,w),J=new pE(I,rt,O),$=new bE(I,rt,O),O.programs=ve.programs,L.capabilities=N,L.extensions=rt,L.properties=H,L.renderLists=ye,L.shadowMap=He,L.state=w,L.info=O}De(),S!==Fn&&(R=new NE(S,n.width,n.height,o,r,s));const Te=new vT(L,I);this.xr=Te,this.getContext=function(){return I},this.getContextAttributes=function(){return I.getContextAttributes()},this.forceContextLoss=function(){const A=rt.get("WEBGL_lose_context");A&&A.loseContext()},this.forceContextRestore=function(){const A=rt.get("WEBGL_lose_context");A&&A.restoreContext()},this.getPixelRatio=function(){return ae},this.setPixelRatio=function(A){A!==void 0&&(ae=A,this.setSize(Q,se,!1))},this.getSize=function(A){return A.set(Q,se)},this.setSize=function(A,F,Y=!0){if(Te.isPresenting){We("WebGLRenderer: Can't change size while VR device is presenting.");return}Q=A,se=F,n.width=Math.floor(A*ae),n.height=Math.floor(F*ae),Y===!0&&(n.style.width=A+"px",n.style.height=F+"px"),R!==null&&R.setSize(n.width,n.height),this.setViewport(0,0,A,F)},this.getDrawingBufferSize=function(A){return A.set(Q*ae,se*ae).floor()},this.setDrawingBufferSize=function(A,F,Y){Q=A,se=F,ae=Y,n.width=Math.floor(A*Y),n.height=Math.floor(F*Y),this.setViewport(0,0,A,F)},this.setEffects=function(A){if(S===Fn){lt("WebGLRenderer: setEffects() requires outputBufferType set to HalfFloatType or FloatType.");return}if(A){for(let F=0;F<A.length;F++)if(A[F].isOutputPass===!0){We("WebGLRenderer: OutputPass is not needed in setEffects(). Tone mapping and color space conversion are applied automatically.");break}}R.setEffects(A||[])},this.getCurrentViewport=function(A){return A.copy(ce)},this.getViewport=function(A){return A.copy(ge)},this.setViewport=function(A,F,Y,W){A.isVector4?ge.set(A.x,A.y,A.z,A.w):ge.set(A,F,Y,W),w.viewport(ce.copy(ge).multiplyScalar(ae).round())},this.getScissor=function(A){return A.copy(qe)},this.setScissor=function(A,F,Y,W){A.isVector4?qe.set(A.x,A.y,A.z,A.w):qe.set(A,F,Y,W),w.scissor(ue.copy(qe).multiplyScalar(ae).round())},this.getScissorTest=function(){return Ve},this.setScissorTest=function(A){w.setScissorTest(Ve=A)},this.setOpaqueSort=function(A){fe=A},this.setTransparentSort=function(A){Ae=A},this.getClearColor=function(A){return A.copy(ie.getClearColor())},this.setClearColor=function(){ie.setClearColor(...arguments)},this.getClearAlpha=function(){return ie.getClearAlpha()},this.setClearAlpha=function(){ie.setClearAlpha(...arguments)},this.clear=function(A=!0,F=!0,Y=!0){let W=0;if(A){let X=!1;if(U!==null){const be=U.texture.format;X=v.has(be)}if(X){const be=U.texture.type,Ne=d.has(be),we=ie.getClearColor(),Ue=ie.getClearAlpha(),ke=we.r,Ke=we.g,Qe=we.b;Ne?(x[0]=ke,x[1]=Ke,x[2]=Qe,x[3]=Ue,I.clearBufferuiv(I.COLOR,0,x)):(y[0]=ke,y[1]=Ke,y[2]=Qe,y[3]=Ue,I.clearBufferiv(I.COLOR,0,y))}else W|=I.COLOR_BUFFER_BIT}F&&(W|=I.DEPTH_BUFFER_BIT,this.state.buffers.depth.setMask(!0)),Y&&(W|=I.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),W!==0&&I.clear(W)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.setNodesHandler=function(A){A.setRenderer(this),D=A},this.dispose=function(){n.removeEventListener("webglcontextlost",ut,!1),n.removeEventListener("webglcontextrestored",et,!1),n.removeEventListener("webglcontextcreationerror",Nn,!1),ie.dispose(),ye.dispose(),_e.dispose(),H.dispose(),pe.dispose(),re.dispose(),Se.dispose(),le.dispose(),ve.dispose(),Te.dispose(),Te.removeEventListener("sessionstart",Uh),Te.removeEventListener("sessionend",kh),yr.stop()};function ut(A){A.preventDefault(),am("WebGLRenderer: Context Lost."),T=!0}function et(){am("WebGLRenderer: Context Restored."),T=!1;const A=O.autoReset,F=He.enabled,Y=He.autoUpdate,W=He.needsUpdate,X=He.type;De(),O.autoReset=A,He.enabled=F,He.autoUpdate=Y,He.needsUpdate=W,He.type=X}function Nn(A){lt("WebGLRenderer: A WebGL context could not be created. Reason: ",A.statusMessage)}function ii(A){const F=A.target;F.removeEventListener("dispose",ii),gv(F)}function gv(A){xv(A),H.remove(A)}function xv(A){const F=H.get(A).programs;F!==void 0&&(F.forEach(function(Y){ve.releaseProgram(Y)}),A.isShaderMaterial&&ve.releaseShaderCache(A))}this.renderBufferDirect=function(A,F,Y,W,X,be){F===null&&(F=Ce);const Ne=X.isMesh&&X.matrixWorld.determinantAffine()<0,we=yv(A,F,Y,W,X);w.setMaterial(W,Ne);let Ue=Y.index,ke=1;if(W.wireframe===!0){if(Ue=te.getWireframeAttribute(Y),Ue===void 0)return;ke=2}const Ke=Y.drawRange,Qe=Y.attributes.position;let Oe=Ke.start*ke,ht=(Ke.start+Ke.count)*ke;be!==null&&(Oe=Math.max(Oe,be.start*ke),ht=Math.min(ht,(be.start+be.count)*ke)),Ue!==null?(Oe=Math.max(Oe,0),ht=Math.min(ht,Ue.count)):Qe!=null&&(Oe=Math.max(Oe,0),ht=Math.min(ht,Qe.count));const Ct=ht-Oe;if(Ct<0||Ct===1/0)return;Se.setup(X,W,we,Y,Ue);let bt,pt=J;if(Ue!==null&&(bt=xe.get(Ue),pt=$,pt.setIndex(bt)),X.isMesh)W.wireframe===!0?(w.setLineWidth(W.wireframeLinewidth*it()),pt.setMode(I.LINES)):pt.setMode(I.TRIANGLES);else if(X.isLine){let $t=W.linewidth;$t===void 0&&($t=1),w.setLineWidth($t*it()),X.isLineSegments?pt.setMode(I.LINES):X.isLineLoop?pt.setMode(I.LINE_LOOP):pt.setMode(I.LINE_STRIP)}else X.isPoints?pt.setMode(I.POINTS):X.isSprite&&pt.setMode(I.TRIANGLES);if(X.isBatchedMesh)if(rt.get("WEBGL_multi_draw"))pt.renderMultiDraw(X._multiDrawStarts,X._multiDrawCounts,X._multiDrawCount);else{const $t=X._multiDrawStarts,Re=X._multiDrawCounts,vn=X._multiDrawCount,ot=Ue?xe.get(Ue).bytesPerElement:1,Pn=H.get(W).currentProgram.getUniforms();for(let ri=0;ri<vn;ri++)Pn.setValue(I,"_gl_DrawID",ri),pt.render($t[ri]/ot,Re[ri])}else if(X.isInstancedMesh)pt.renderInstances(Oe,Ct,X.count);else if(Y.isInstancedBufferGeometry){const $t=Y._maxInstanceCount!==void 0?Y._maxInstanceCount:1/0,Re=Math.min(Y.instanceCount,$t);pt.renderInstances(Oe,Ct,Re)}else pt.render(Oe,Ct)};function Ih(A,F,Y){A.transparent===!0&&A.side===di&&A.forceSinglePass===!1?(A.side=gn,A.needsUpdate=!0,fo(A,F,Y),A.side=gr,A.needsUpdate=!0,fo(A,F,Y),A.side=di):fo(A,F,Y)}this.compile=function(A,F,Y=null){Y===null&&(Y=A),b=_e.get(Y),b.init(F),_.push(b),Y.traverseVisible(function(X){X.isLight&&X.layers.test(F.layers)&&(b.pushLight(X),X.castShadow&&b.pushShadow(X))}),A!==Y&&A.traverseVisible(function(X){X.isLight&&X.layers.test(F.layers)&&(b.pushLight(X),X.castShadow&&b.pushShadow(X))}),b.setupLights();const W=new Set;return A.traverse(function(X){if(!(X.isMesh||X.isPoints||X.isLine||X.isSprite))return;const be=X.material;if(be)if(Array.isArray(be))for(let Ne=0;Ne<be.length;Ne++){const we=be[Ne];Ih(we,Y,X),W.add(we)}else Ih(be,Y,X),W.add(be)}),b=_.pop(),W},this.compileAsync=function(A,F,Y=null){const W=this.compile(A,F,Y);return new Promise(X=>{function be(){if(W.forEach(function(Ne){H.get(Ne).currentProgram.isReady()&&W.delete(Ne)}),W.size===0){X(A);return}setTimeout(be,10)}rt.get("KHR_parallel_shader_compile")!==null?be():setTimeout(be,10)})};let yc=null;function vv(A){yc&&yc(A)}function Uh(){yr.stop()}function kh(){yr.start()}const yr=new Jx;yr.setAnimationLoop(vv),typeof self<"u"&&yr.setContext(self),this.setAnimationLoop=function(A){yc=A,Te.setAnimationLoop(A),A===null?yr.stop():yr.start()},Te.addEventListener("sessionstart",Uh),Te.addEventListener("sessionend",kh),this.render=function(A,F){if(F!==void 0&&F.isCamera!==!0){lt("WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(T===!0)return;D!==null&&D.renderStart(A,F);const Y=Te.enabled===!0&&Te.isPresenting===!0,W=R!==null&&(U===null||Y)&&R.begin(L,U);if(A.matrixWorldAutoUpdate===!0&&A.updateMatrixWorld(),F.parent===null&&F.matrixWorldAutoUpdate===!0&&F.updateMatrixWorld(),Te.enabled===!0&&Te.isPresenting===!0&&(R===null||R.isCompositing()===!1)&&(Te.cameraAutoUpdate===!0&&Te.updateCamera(F),F=Te.getCamera()),A.isScene===!0&&A.onBeforeRender(L,A,F,U),b=_e.get(A,_.length),b.init(F),b.state.textureUnits=ee.getTextureUnits(),_.push(b),he.multiplyMatrices(F.projectionMatrix,F.matrixWorldInverse),Xe.setFromProjectionMatrix(he,hi,F.reversedDepth),me=this.localClippingEnabled,K=Fe.init(this.clippingPlanes,me),E=ye.get(A,C.length),E.init(),C.push(E),Te.enabled===!0&&Te.isPresenting===!0){const Ne=L.xr.getDepthSensingMesh();Ne!==null&&Sc(Ne,F,-1/0,L.sortObjects)}Sc(A,F,0,L.sortObjects),E.finish(),L.sortObjects===!0&&E.sort(fe,Ae,F.reversedDepth),ze=Te.enabled===!1||Te.isPresenting===!1||Te.hasDepthSensing()===!1,ze&&ie.addToRenderList(E,A),this.info.render.frame++,this.info.autoReset===!0&&this.info.reset(),K===!0&&Fe.beginShadows();const X=b.state.shadowsArray;if(He.render(X,A,F),K===!0&&Fe.endShadows(),(W&&R.hasRenderPass())===!1){const Ne=E.opaque,we=E.transmissive;if(b.setupLights(),F.isArrayCamera){const Ue=F.cameras;if(we.length>0)for(let ke=0,Ke=Ue.length;ke<Ke;ke++){const Qe=Ue[ke];Oh(Ne,we,A,Qe)}ze&&ie.render(A);for(let ke=0,Ke=Ue.length;ke<Ke;ke++){const Qe=Ue[ke];Fh(E,A,Qe,Qe.viewport)}}else we.length>0&&Oh(Ne,we,A,F),ze&&ie.render(A),Fh(E,A,F)}U!==null&&B===0&&(ee.updateMultisampleRenderTarget(U),ee.updateRenderTargetMipmap(U)),W&&R.end(L),A.isScene===!0&&A.onAfterRender(L,A,F),Se.resetDefaultState(),q=-1,ne=null,_.pop(),_.length>0?(b=_[_.length-1],ee.setTextureUnits(b.state.textureUnits),K===!0&&Fe.setGlobalState(L.clippingPlanes,b.state.camera)):b=null,C.pop(),C.length>0?E=C[C.length-1]:E=null,D!==null&&D.renderEnd()};function Sc(A,F,Y,W){if(A.visible===!1)return;if(A.layers.test(F.layers)){if(A.isGroup)Y=A.renderOrder;else if(A.isLOD)A.autoUpdate===!0&&A.update(F);else if(A.isLightProbeGrid)b.pushLightProbeGrid(A);else if(A.isLight)b.pushLight(A),A.castShadow&&b.pushShadow(A);else if(A.isSprite){if(!A.frustumCulled||Xe.intersectsSprite(A)){W&&Ee.setFromMatrixPosition(A.matrixWorld).applyMatrix4(he);const Ne=re.update(A),we=A.material;we.visible&&E.push(A,Ne,we,Y,Ee.z,null)}}else if((A.isMesh||A.isLine||A.isPoints)&&(!A.frustumCulled||Xe.intersectsObject(A))){const Ne=re.update(A),we=A.material;if(W&&(A.boundingSphere!==void 0?(A.boundingSphere===null&&A.computeBoundingSphere(),Ee.copy(A.boundingSphere.center)):(Ne.boundingSphere===null&&Ne.computeBoundingSphere(),Ee.copy(Ne.boundingSphere.center)),Ee.applyMatrix4(A.matrixWorld).applyMatrix4(he)),Array.isArray(we)){const Ue=Ne.groups;for(let ke=0,Ke=Ue.length;ke<Ke;ke++){const Qe=Ue[ke],Oe=we[Qe.materialIndex];Oe&&Oe.visible&&E.push(A,Ne,Oe,Y,Ee.z,Qe)}}else we.visible&&E.push(A,Ne,we,Y,Ee.z,null)}}const be=A.children;for(let Ne=0,we=be.length;Ne<we;Ne++)Sc(be[Ne],F,Y,W)}function Fh(A,F,Y,W){const{opaque:X,transmissive:be,transparent:Ne}=A;b.setupLightsView(Y),K===!0&&Fe.setGlobalState(L.clippingPlanes,Y),W&&w.viewport(ce.copy(W)),X.length>0&&uo(X,F,Y),be.length>0&&uo(be,F,Y),Ne.length>0&&uo(Ne,F,Y),w.buffers.depth.setTest(!0),w.buffers.depth.setMask(!0),w.buffers.color.setMask(!0),w.setPolygonOffset(!1)}function Oh(A,F,Y,W){if((Y.isScene===!0?Y.overrideMaterial:null)!==null)return;if(b.state.transmissionRenderTarget[W.id]===void 0){const Oe=rt.has("EXT_color_buffer_half_float")||rt.has("EXT_color_buffer_float");b.state.transmissionRenderTarget[W.id]=new xi(1,1,{generateMipmaps:!0,type:Oe?Oi:Fn,minFilter:Ir,samples:Math.max(4,N.samples),stencilBuffer:s,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:st.workingColorSpace})}const be=b.state.transmissionRenderTarget[W.id],Ne=W.viewport||ce;be.setSize(Ne.z*L.transmissionResolutionScale,Ne.w*L.transmissionResolutionScale);const we=L.getRenderTarget(),Ue=L.getActiveCubeFace(),ke=L.getActiveMipmapLevel();L.setRenderTarget(be),L.getClearColor(Ye),Be=L.getClearAlpha(),Be<1&&L.setClearColor(16777215,.5),L.clear(),ze&&ie.render(Y);const Ke=L.toneMapping;L.toneMapping=gi;const Qe=W.viewport;if(W.viewport!==void 0&&(W.viewport=void 0),b.setupLightsView(W),K===!0&&Fe.setGlobalState(L.clippingPlanes,W),uo(A,Y,W),ee.updateMultisampleRenderTarget(be),ee.updateRenderTargetMipmap(be),rt.has("WEBGL_multisampled_render_to_texture")===!1){let Oe=!1;for(let ht=0,Ct=F.length;ht<Ct;ht++){const bt=F[ht],{object:pt,geometry:$t,material:Re,group:vn}=bt;if(Re.side===di&&pt.layers.test(W.layers)){const ot=Re.side;Re.side=gn,Re.needsUpdate=!0,Bh(pt,Y,W,$t,Re,vn),Re.side=ot,Re.needsUpdate=!0,Oe=!0}}Oe===!0&&(ee.updateMultisampleRenderTarget(be),ee.updateRenderTargetMipmap(be))}L.setRenderTarget(we,Ue,ke),L.setClearColor(Ye,Be),Qe!==void 0&&(W.viewport=Qe),L.toneMapping=Ke}function uo(A,F,Y){const W=F.isScene===!0?F.overrideMaterial:null;for(let X=0,be=A.length;X<be;X++){const Ne=A[X],{object:we,geometry:Ue,group:ke}=Ne;let Ke=Ne.material;Ke.allowOverride===!0&&W!==null&&(Ke=W),we.layers.test(Y.layers)&&Bh(we,F,Y,Ue,Ke,ke)}}function Bh(A,F,Y,W,X,be){A.onBeforeRender(L,F,Y,W,X,be),A.modelViewMatrix.multiplyMatrices(Y.matrixWorldInverse,A.matrixWorld),A.normalMatrix.getNormalMatrix(A.modelViewMatrix),X.onBeforeRender(L,F,Y,W,A,be),X.transparent===!0&&X.side===di&&X.forceSinglePass===!1?(X.side=gn,X.needsUpdate=!0,L.renderBufferDirect(Y,F,W,X,A,be),X.side=gr,X.needsUpdate=!0,L.renderBufferDirect(Y,F,W,X,A,be),X.side=di):L.renderBufferDirect(Y,F,W,X,A,be),A.onAfterRender(L,F,Y,W,X,be)}function fo(A,F,Y){F.isScene!==!0&&(F=Ce);const W=H.get(A),X=b.state.lights,be=b.state.shadowsArray,Ne=X.state.version,we=ve.getParameters(A,X.state,be,F,Y,b.state.lightProbeGridArray),Ue=ve.getProgramCacheKey(we);let ke=W.programs;W.environment=A.isMeshStandardMaterial||A.isMeshLambertMaterial||A.isMeshPhongMaterial?F.environment:null,W.fog=F.fog;const Ke=A.isMeshStandardMaterial||A.isMeshLambertMaterial&&!A.envMap||A.isMeshPhongMaterial&&!A.envMap;W.envMap=pe.get(A.envMap||W.environment,Ke),W.envMapRotation=W.environment!==null&&A.envMap===null?F.environmentRotation:A.envMapRotation,ke===void 0&&(A.addEventListener("dispose",ii),ke=new Map,W.programs=ke);let Qe=ke.get(Ue);if(Qe!==void 0){if(W.currentProgram===Qe&&W.lightsStateVersion===Ne)return Vh(A,we),Qe}else we.uniforms=ve.getUniforms(A),D!==null&&A.isNodeMaterial&&D.build(A,Y,we),A.onBeforeCompile(we,L),Qe=ve.acquireProgram(we,Ue),ke.set(Ue,Qe),W.uniforms=we.uniforms;const Oe=W.uniforms;return(!A.isShaderMaterial&&!A.isRawShaderMaterial||A.clipping===!0)&&(Oe.clippingPlanes=Fe.uniform),Vh(A,we),W.needsLights=Mv(A),W.lightsStateVersion=Ne,W.needsLights&&(Oe.ambientLightColor.value=X.state.ambient,Oe.lightProbe.value=X.state.probe,Oe.directionalLights.value=X.state.directional,Oe.directionalLightShadows.value=X.state.directionalShadow,Oe.spotLights.value=X.state.spot,Oe.spotLightShadows.value=X.state.spotShadow,Oe.rectAreaLights.value=X.state.rectArea,Oe.ltc_1.value=X.state.rectAreaLTC1,Oe.ltc_2.value=X.state.rectAreaLTC2,Oe.pointLights.value=X.state.point,Oe.pointLightShadows.value=X.state.pointShadow,Oe.hemisphereLights.value=X.state.hemi,Oe.directionalShadowMatrix.value=X.state.directionalShadowMatrix,Oe.spotLightMatrix.value=X.state.spotLightMatrix,Oe.spotLightMap.value=X.state.spotLightMap,Oe.pointShadowMatrix.value=X.state.pointShadowMatrix),W.lightProbeGrid=b.state.lightProbeGridArray.length>0,W.currentProgram=Qe,W.uniformsList=null,Qe}function zh(A){if(A.uniformsList===null){const F=A.currentProgram.getUniforms();A.uniformsList=_l.seqWithValue(F.seq,A.uniforms)}return A.uniformsList}function Vh(A,F){const Y=H.get(A);Y.outputColorSpace=F.outputColorSpace,Y.batching=F.batching,Y.batchingColor=F.batchingColor,Y.instancing=F.instancing,Y.instancingColor=F.instancingColor,Y.instancingMorph=F.instancingMorph,Y.skinning=F.skinning,Y.morphTargets=F.morphTargets,Y.morphNormals=F.morphNormals,Y.morphColors=F.morphColors,Y.morphTargetsCount=F.morphTargetsCount,Y.numClippingPlanes=F.numClippingPlanes,Y.numIntersection=F.numClipIntersection,Y.vertexAlphas=F.vertexAlphas,Y.vertexTangents=F.vertexTangents,Y.toneMapping=F.toneMapping}function _v(A,F){if(A.length===0)return null;if(A.length===1)return A[0].texture!==null?A[0]:null;M.setFromMatrixPosition(F.matrixWorld);for(let Y=0,W=A.length;Y<W;Y++){const X=A[Y];if(X.texture!==null&&X.boundingBox.containsPoint(M))return X}return null}function yv(A,F,Y,W,X){F.isScene!==!0&&(F=Ce),ee.resetTextureUnits();const be=F.fog,Ne=W.isMeshStandardMaterial||W.isMeshLambertMaterial||W.isMeshPhongMaterial?F.environment:null,we=U===null?L.outputColorSpace:U.isXRRenderTarget===!0?U.texture.colorSpace:st.workingColorSpace,Ue=W.isMeshStandardMaterial||W.isMeshLambertMaterial&&!W.envMap||W.isMeshPhongMaterial&&!W.envMap,ke=pe.get(W.envMap||Ne,Ue),Ke=W.vertexColors===!0&&!!Y.attributes.color&&Y.attributes.color.itemSize===4,Qe=!!Y.attributes.tangent&&(!!W.normalMap||W.anisotropy>0),Oe=!!Y.morphAttributes.position,ht=!!Y.morphAttributes.normal,Ct=!!Y.morphAttributes.color;let bt=gi;W.toneMapped&&(U===null||U.isXRRenderTarget===!0)&&(bt=L.toneMapping);const pt=Y.morphAttributes.position||Y.morphAttributes.normal||Y.morphAttributes.color,$t=pt!==void 0?pt.length:0,Re=H.get(W),vn=b.state.lights;if(K===!0&&(me===!0||A!==ne)){const gt=A===ne&&W.id===q;Fe.setState(W,A,gt)}let ot=!1;W.version===Re.__version?(Re.needsLights&&Re.lightsStateVersion!==vn.state.version||Re.outputColorSpace!==we||X.isBatchedMesh&&Re.batching===!1||!X.isBatchedMesh&&Re.batching===!0||X.isBatchedMesh&&Re.batchingColor===!0&&X.colorTexture===null||X.isBatchedMesh&&Re.batchingColor===!1&&X.colorTexture!==null||X.isInstancedMesh&&Re.instancing===!1||!X.isInstancedMesh&&Re.instancing===!0||X.isSkinnedMesh&&Re.skinning===!1||!X.isSkinnedMesh&&Re.skinning===!0||X.isInstancedMesh&&Re.instancingColor===!0&&X.instanceColor===null||X.isInstancedMesh&&Re.instancingColor===!1&&X.instanceColor!==null||X.isInstancedMesh&&Re.instancingMorph===!0&&X.morphTexture===null||X.isInstancedMesh&&Re.instancingMorph===!1&&X.morphTexture!==null||Re.envMap!==ke||W.fog===!0&&Re.fog!==be||Re.numClippingPlanes!==void 0&&(Re.numClippingPlanes!==Fe.numPlanes||Re.numIntersection!==Fe.numIntersection)||Re.vertexAlphas!==Ke||Re.vertexTangents!==Qe||Re.morphTargets!==Oe||Re.morphNormals!==ht||Re.morphColors!==Ct||Re.toneMapping!==bt||Re.morphTargetsCount!==$t||!!Re.lightProbeGrid!=b.state.lightProbeGridArray.length>0)&&(ot=!0):(ot=!0,Re.__version=W.version);let Pn=Re.currentProgram;ot===!0&&(Pn=fo(W,F,X),D&&W.isNodeMaterial&&D.onUpdateProgram(W,Pn,Re));let ri=!1,Vi=!1,Kr=!1;const mt=Pn.getUniforms(),Rt=Re.uniforms;if(w.useProgram(Pn.program)&&(ri=!0,Vi=!0,Kr=!0),W.id!==q&&(q=W.id,Vi=!0),Re.needsLights){const gt=_v(b.state.lightProbeGridArray,X);Re.lightProbeGrid!==gt&&(Re.lightProbeGrid=gt,Vi=!0)}if(ri||ne!==A){w.buffers.depth.getReversed()&&A.reversedDepth!==!0&&(A._reversedDepth=!0,A.updateProjectionMatrix()),mt.setValue(I,"projectionMatrix",A.projectionMatrix),mt.setValue(I,"viewMatrix",A.matrixWorldInverse);const Gi=mt.map.cameraPosition;Gi!==void 0&&Gi.setValue(I,je.setFromMatrixPosition(A.matrixWorld)),N.logarithmicDepthBuffer&&mt.setValue(I,"logDepthBufFC",2/(Math.log(A.far+1)/Math.LN2)),(W.isMeshPhongMaterial||W.isMeshToonMaterial||W.isMeshLambertMaterial||W.isMeshBasicMaterial||W.isMeshStandardMaterial||W.isShaderMaterial)&&mt.setValue(I,"isOrthographic",A.isOrthographicCamera===!0),ne!==A&&(ne=A,Vi=!0,Kr=!0)}if(Re.needsLights&&(vn.state.directionalShadowMap.length>0&&mt.setValue(I,"directionalShadowMap",vn.state.directionalShadowMap,ee),vn.state.spotShadowMap.length>0&&mt.setValue(I,"spotShadowMap",vn.state.spotShadowMap,ee),vn.state.pointShadowMap.length>0&&mt.setValue(I,"pointShadowMap",vn.state.pointShadowMap,ee)),X.isSkinnedMesh){mt.setOptional(I,X,"bindMatrix"),mt.setOptional(I,X,"bindMatrixInverse");const gt=X.skeleton;gt&&(gt.boneTexture===null&&gt.computeBoneTexture(),mt.setValue(I,"boneTexture",gt.boneTexture,ee))}X.isBatchedMesh&&(mt.setOptional(I,X,"batchingTexture"),mt.setValue(I,"batchingTexture",X._matricesTexture,ee),mt.setOptional(I,X,"batchingIdTexture"),mt.setValue(I,"batchingIdTexture",X._indirectTexture,ee),mt.setOptional(I,X,"batchingColorTexture"),X._colorsTexture!==null&&mt.setValue(I,"batchingColorTexture",X._colorsTexture,ee));const Hi=Y.morphAttributes;if((Hi.position!==void 0||Hi.normal!==void 0||Hi.color!==void 0)&&P.update(X,Y,Pn),(Vi||Re.receiveShadow!==X.receiveShadow)&&(Re.receiveShadow=X.receiveShadow,mt.setValue(I,"receiveShadow",X.receiveShadow)),(W.isMeshStandardMaterial||W.isMeshLambertMaterial||W.isMeshPhongMaterial)&&W.envMap===null&&F.environment!==null&&(Rt.envMapIntensity.value=F.environmentIntensity),Rt.dfgLUT!==void 0&&(Rt.dfgLUT.value=wT()),Vi){if(mt.setValue(I,"toneMappingExposure",L.toneMappingExposure),Re.needsLights&&Sv(Rt,Kr),be&&W.fog===!0&&Ie.refreshFogUniforms(Rt,be),Ie.refreshMaterialUniforms(Rt,W,ae,se,b.state.transmissionRenderTarget[A.id]),Re.needsLights&&Re.lightProbeGrid){const gt=Re.lightProbeGrid;Rt.probesSH.value=gt.texture,Rt.probesMin.value.copy(gt.boundingBox.min),Rt.probesMax.value.copy(gt.boundingBox.max),Rt.probesResolution.value.copy(gt.resolution)}_l.upload(I,zh(Re),Rt,ee)}if(W.isShaderMaterial&&W.uniformsNeedUpdate===!0&&(_l.upload(I,zh(Re),Rt,ee),W.uniformsNeedUpdate=!1),W.isSpriteMaterial&&mt.setValue(I,"center",X.center),mt.setValue(I,"modelViewMatrix",X.modelViewMatrix),mt.setValue(I,"normalMatrix",X.normalMatrix),mt.setValue(I,"modelMatrix",X.matrixWorld),W.uniformsGroups!==void 0){const gt=W.uniformsGroups;for(let Gi=0,Zr=gt.length;Gi<Zr;Gi++){const Hh=gt[Gi];le.update(Hh,Pn),le.bind(Hh,Pn)}}return Pn}function Sv(A,F){A.ambientLightColor.needsUpdate=F,A.lightProbe.needsUpdate=F,A.directionalLights.needsUpdate=F,A.directionalLightShadows.needsUpdate=F,A.pointLights.needsUpdate=F,A.pointLightShadows.needsUpdate=F,A.spotLights.needsUpdate=F,A.spotLightShadows.needsUpdate=F,A.rectAreaLights.needsUpdate=F,A.hemisphereLights.needsUpdate=F}function Mv(A){return A.isMeshLambertMaterial||A.isMeshToonMaterial||A.isMeshPhongMaterial||A.isMeshStandardMaterial||A.isShadowMaterial||A.isShaderMaterial&&A.lights===!0}this.getActiveCubeFace=function(){return Z},this.getActiveMipmapLevel=function(){return B},this.getRenderTarget=function(){return U},this.setRenderTargetTextures=function(A,F,Y){const W=H.get(A);W.__autoAllocateDepthBuffer=A.resolveDepthBuffer===!1,W.__autoAllocateDepthBuffer===!1&&(W.__useRenderToTexture=!1),H.get(A.texture).__webglTexture=F,H.get(A.depthTexture).__webglTexture=W.__autoAllocateDepthBuffer?void 0:Y,W.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(A,F){const Y=H.get(A);Y.__webglFramebuffer=F,Y.__useDefaultFramebuffer=F===void 0},this.setRenderTarget=function(A,F=0,Y=0){U=A,Z=F,B=Y;let W=null,X=!1,be=!1;if(A){const we=H.get(A);if(we.__useDefaultFramebuffer!==void 0){w.bindFramebuffer(I.FRAMEBUFFER,we.__webglFramebuffer),ce.copy(A.viewport),ue.copy(A.scissor),Le=A.scissorTest,w.viewport(ce),w.scissor(ue),w.setScissorTest(Le),q=-1;return}else if(we.__webglFramebuffer===void 0)ee.setupRenderTarget(A);else if(we.__hasExternalTextures)ee.rebindTextures(A,H.get(A.texture).__webglTexture,H.get(A.depthTexture).__webglTexture);else if(A.depthBuffer){const Ke=A.depthTexture;if(we.__boundDepthTexture!==Ke){if(Ke!==null&&H.has(Ke)&&(A.width!==Ke.image.width||A.height!==Ke.image.height))throw new Error("THREE.WebGLRenderer: Attached DepthTexture is initialized to the incorrect size.");ee.setupDepthRenderbuffer(A)}}const Ue=A.texture;(Ue.isData3DTexture||Ue.isDataArrayTexture||Ue.isCompressedArrayTexture)&&(be=!0);const ke=H.get(A).__webglFramebuffer;A.isWebGLCubeRenderTarget?(Array.isArray(ke[F])?W=ke[F][Y]:W=ke[F],X=!0):A.samples>0&&ee.useMultisampledRTT(A)===!1?W=H.get(A).__webglMultisampledFramebuffer:Array.isArray(ke)?W=ke[Y]:W=ke,ce.copy(A.viewport),ue.copy(A.scissor),Le=A.scissorTest}else ce.copy(ge).multiplyScalar(ae).floor(),ue.copy(qe).multiplyScalar(ae).floor(),Le=Ve;if(Y!==0&&(W=V),w.bindFramebuffer(I.FRAMEBUFFER,W)&&w.drawBuffers(A,W),w.viewport(ce),w.scissor(ue),w.setScissorTest(Le),X){const we=H.get(A.texture);I.framebufferTexture2D(I.FRAMEBUFFER,I.COLOR_ATTACHMENT0,I.TEXTURE_CUBE_MAP_POSITIVE_X+F,we.__webglTexture,Y)}else if(be){const we=F;for(let Ue=0;Ue<A.textures.length;Ue++){const ke=H.get(A.textures[Ue]);I.framebufferTextureLayer(I.FRAMEBUFFER,I.COLOR_ATTACHMENT0+Ue,ke.__webglTexture,Y,we)}}else if(A!==null&&Y!==0){const we=H.get(A.texture);I.framebufferTexture2D(I.FRAMEBUFFER,I.COLOR_ATTACHMENT0,I.TEXTURE_2D,we.__webglTexture,Y)}q=-1},this.readRenderTargetPixels=function(A,F,Y,W,X,be,Ne,we=0){if(!(A&&A.isWebGLRenderTarget)){lt("WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let Ue=H.get(A).__webglFramebuffer;if(A.isWebGLCubeRenderTarget&&Ne!==void 0&&(Ue=Ue[Ne]),Ue){w.bindFramebuffer(I.FRAMEBUFFER,Ue);try{const ke=A.textures[we],Ke=ke.format,Qe=ke.type;if(A.textures.length>1&&I.readBuffer(I.COLOR_ATTACHMENT0+we),!N.textureFormatReadable(Ke)){lt("WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!N.textureTypeReadable(Qe)){lt("WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}F>=0&&F<=A.width-W&&Y>=0&&Y<=A.height-X&&I.readPixels(F,Y,W,X,oe.convert(Ke),oe.convert(Qe),be)}finally{const ke=U!==null?H.get(U).__webglFramebuffer:null;w.bindFramebuffer(I.FRAMEBUFFER,ke)}}},this.readRenderTargetPixelsAsync=async function(A,F,Y,W,X,be,Ne,we=0){if(!(A&&A.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let Ue=H.get(A).__webglFramebuffer;if(A.isWebGLCubeRenderTarget&&Ne!==void 0&&(Ue=Ue[Ne]),Ue)if(F>=0&&F<=A.width-W&&Y>=0&&Y<=A.height-X){w.bindFramebuffer(I.FRAMEBUFFER,Ue);const ke=A.textures[we],Ke=ke.format,Qe=ke.type;if(A.textures.length>1&&I.readBuffer(I.COLOR_ATTACHMENT0+we),!N.textureFormatReadable(Ke))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!N.textureTypeReadable(Qe))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");const Oe=I.createBuffer();I.bindBuffer(I.PIXEL_PACK_BUFFER,Oe),I.bufferData(I.PIXEL_PACK_BUFFER,be.byteLength,I.STREAM_READ),I.readPixels(F,Y,W,X,oe.convert(Ke),oe.convert(Qe),0);const ht=U!==null?H.get(U).__webglFramebuffer:null;w.bindFramebuffer(I.FRAMEBUFFER,ht);const Ct=I.fenceSync(I.SYNC_GPU_COMMANDS_COMPLETE,0);return I.flush(),await PS(I,Ct,4),I.bindBuffer(I.PIXEL_PACK_BUFFER,Oe),I.getBufferSubData(I.PIXEL_PACK_BUFFER,0,be),I.deleteBuffer(Oe),I.deleteSync(Ct),be}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(A,F=null,Y=0){const W=Math.pow(2,-Y),X=Math.floor(A.image.width*W),be=Math.floor(A.image.height*W),Ne=F!==null?F.x:0,we=F!==null?F.y:0;ee.setTexture2D(A,0),I.copyTexSubImage2D(I.TEXTURE_2D,Y,0,0,Ne,we,X,be),w.unbindTexture()},this.copyTextureToTexture=function(A,F,Y=null,W=null,X=0,be=0){let Ne,we,Ue,ke,Ke,Qe,Oe,ht,Ct;const bt=A.isCompressedTexture?A.mipmaps[be]:A.image;if(Y!==null)Ne=Y.max.x-Y.min.x,we=Y.max.y-Y.min.y,Ue=Y.isBox3?Y.max.z-Y.min.z:1,ke=Y.min.x,Ke=Y.min.y,Qe=Y.isBox3?Y.min.z:0;else{const Rt=Math.pow(2,-X);Ne=Math.floor(bt.width*Rt),we=Math.floor(bt.height*Rt),A.isDataArrayTexture?Ue=bt.depth:A.isData3DTexture?Ue=Math.floor(bt.depth*Rt):Ue=1,ke=0,Ke=0,Qe=0}W!==null?(Oe=W.x,ht=W.y,Ct=W.z):(Oe=0,ht=0,Ct=0);const pt=oe.convert(F.format),$t=oe.convert(F.type);let Re;F.isData3DTexture?(ee.setTexture3D(F,0),Re=I.TEXTURE_3D):F.isDataArrayTexture||F.isCompressedArrayTexture?(ee.setTexture2DArray(F,0),Re=I.TEXTURE_2D_ARRAY):(ee.setTexture2D(F,0),Re=I.TEXTURE_2D),w.activeTexture(I.TEXTURE0),w.pixelStorei(I.UNPACK_FLIP_Y_WEBGL,F.flipY),w.pixelStorei(I.UNPACK_PREMULTIPLY_ALPHA_WEBGL,F.premultiplyAlpha),w.pixelStorei(I.UNPACK_ALIGNMENT,F.unpackAlignment);const vn=w.getParameter(I.UNPACK_ROW_LENGTH),ot=w.getParameter(I.UNPACK_IMAGE_HEIGHT),Pn=w.getParameter(I.UNPACK_SKIP_PIXELS),ri=w.getParameter(I.UNPACK_SKIP_ROWS),Vi=w.getParameter(I.UNPACK_SKIP_IMAGES);w.pixelStorei(I.UNPACK_ROW_LENGTH,bt.width),w.pixelStorei(I.UNPACK_IMAGE_HEIGHT,bt.height),w.pixelStorei(I.UNPACK_SKIP_PIXELS,ke),w.pixelStorei(I.UNPACK_SKIP_ROWS,Ke),w.pixelStorei(I.UNPACK_SKIP_IMAGES,Qe);const Kr=A.isDataArrayTexture||A.isData3DTexture,mt=F.isDataArrayTexture||F.isData3DTexture;if(A.isDepthTexture){const Rt=H.get(A),Hi=H.get(F),gt=H.get(Rt.__renderTarget),Gi=H.get(Hi.__renderTarget);w.bindFramebuffer(I.READ_FRAMEBUFFER,gt.__webglFramebuffer),w.bindFramebuffer(I.DRAW_FRAMEBUFFER,Gi.__webglFramebuffer);for(let Zr=0;Zr<Ue;Zr++)Kr&&(I.framebufferTextureLayer(I.READ_FRAMEBUFFER,I.COLOR_ATTACHMENT0,H.get(A).__webglTexture,X,Qe+Zr),I.framebufferTextureLayer(I.DRAW_FRAMEBUFFER,I.COLOR_ATTACHMENT0,H.get(F).__webglTexture,be,Ct+Zr)),I.blitFramebuffer(ke,Ke,Ne,we,Oe,ht,Ne,we,I.DEPTH_BUFFER_BIT,I.NEAREST);w.bindFramebuffer(I.READ_FRAMEBUFFER,null),w.bindFramebuffer(I.DRAW_FRAMEBUFFER,null)}else if(X!==0||A.isRenderTargetTexture||H.has(A)){const Rt=H.get(A),Hi=H.get(F);w.bindFramebuffer(I.READ_FRAMEBUFFER,G),w.bindFramebuffer(I.DRAW_FRAMEBUFFER,k);for(let gt=0;gt<Ue;gt++)Kr?I.framebufferTextureLayer(I.READ_FRAMEBUFFER,I.COLOR_ATTACHMENT0,Rt.__webglTexture,X,Qe+gt):I.framebufferTexture2D(I.READ_FRAMEBUFFER,I.COLOR_ATTACHMENT0,I.TEXTURE_2D,Rt.__webglTexture,X),mt?I.framebufferTextureLayer(I.DRAW_FRAMEBUFFER,I.COLOR_ATTACHMENT0,Hi.__webglTexture,be,Ct+gt):I.framebufferTexture2D(I.DRAW_FRAMEBUFFER,I.COLOR_ATTACHMENT0,I.TEXTURE_2D,Hi.__webglTexture,be),X!==0?I.blitFramebuffer(ke,Ke,Ne,we,Oe,ht,Ne,we,I.COLOR_BUFFER_BIT,I.NEAREST):mt?I.copyTexSubImage3D(Re,be,Oe,ht,Ct+gt,ke,Ke,Ne,we):I.copyTexSubImage2D(Re,be,Oe,ht,ke,Ke,Ne,we);w.bindFramebuffer(I.READ_FRAMEBUFFER,null),w.bindFramebuffer(I.DRAW_FRAMEBUFFER,null)}else mt?A.isDataTexture||A.isData3DTexture?I.texSubImage3D(Re,be,Oe,ht,Ct,Ne,we,Ue,pt,$t,bt.data):F.isCompressedArrayTexture?I.compressedTexSubImage3D(Re,be,Oe,ht,Ct,Ne,we,Ue,pt,bt.data):I.texSubImage3D(Re,be,Oe,ht,Ct,Ne,we,Ue,pt,$t,bt):A.isDataTexture?I.texSubImage2D(I.TEXTURE_2D,be,Oe,ht,Ne,we,pt,$t,bt.data):A.isCompressedTexture?I.compressedTexSubImage2D(I.TEXTURE_2D,be,Oe,ht,bt.width,bt.height,pt,bt.data):I.texSubImage2D(I.TEXTURE_2D,be,Oe,ht,Ne,we,pt,$t,bt);w.pixelStorei(I.UNPACK_ROW_LENGTH,vn),w.pixelStorei(I.UNPACK_IMAGE_HEIGHT,ot),w.pixelStorei(I.UNPACK_SKIP_PIXELS,Pn),w.pixelStorei(I.UNPACK_SKIP_ROWS,ri),w.pixelStorei(I.UNPACK_SKIP_IMAGES,Vi),be===0&&F.generateMipmaps&&I.generateMipmap(Re),w.unbindTexture()},this.initRenderTarget=function(A){H.get(A).__webglFramebuffer===void 0&&ee.setupRenderTarget(A)},this.initTexture=function(A){A.isCubeTexture?ee.setTextureCube(A,0):A.isData3DTexture?ee.setTexture3D(A,0):A.isDataArrayTexture||A.isCompressedArrayTexture?ee.setTexture2DArray(A,0):ee.setTexture2D(A,0),w.unbindTexture()},this.resetState=function(){Z=0,B=0,U=null,w.reset(),Se.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return hi}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const n=this.getContext();n.drawingBufferColorSpace=st._getDrawingBufferColorSpace(e),n.unpackColorSpace=st._getUnpackColorSpace()}}const bT=({state:t,onClick:e})=>{const n=j.useRef(null),i=j.useRef(t);j.useEffect(()=>{i.current=t},[t]),j.useEffect(()=>{const a=n.current;if(!a)return;let o=window.innerWidth,l=window.innerHeight;const c=new l1,h=new kn(48,o/l,.1,1e3);h.position.z=5;const f=new ET({alpha:!0,antialias:!0});f.setSize(o,l),f.setPixelRatio(Math.min(window.devicePixelRatio,2)),a.innerHTML="",a.appendChild(f.domElement);const u=3e3,p=new ln,g=new Float32Array(u*3),S=new Float32Array(u*3),v=new Float32Array(u*3),d=1.7;for(let fe=0;fe<u;fe++){const Ae=Math.acos(-1+2*fe/u),ge=Math.sqrt(u*Math.PI)*Ae,qe=d*Math.cos(ge)*Math.sin(Ae),Ve=d*Math.sin(ge)*Math.sin(Ae),Xe=d*Math.cos(Ae);g[fe*3]=qe,g[fe*3+1]=Ve,g[fe*3+2]=Xe,S[fe*3]=qe,S[fe*3+1]=Ve,S[fe*3+2]=Xe,v[fe*3]=0,v[fe*3+1]=.9,v[fe*3+2]=1}p.setAttribute("position",new bn(g,3)),p.setAttribute("color",new bn(v,3));const x=new lf({size:.045,vertexColors:!0,transparent:!0,opacity:.92,blending:Cr}),y=new wm(p,x);c.add(y);const M=700,E=new ln,b=new Float32Array(M*3);for(let fe=0;fe<M;fe++)b[fe*3]=(Math.random()-.5)*24,b[fe*3+1]=(Math.random()-.5)*24,b[fe*3+2]=(Math.random()-.5)*18-4;E.setAttribute("position",new bn(b,3));const C=new lf({size:.03,color:61695,transparent:!0,opacity:.4,blending:Cr}),_=new wm(E,C);c.add(_);const R=new Sh(1.2,3),L=new Da({color:54527,wireframe:!0,transparent:!0,opacity:.22,blending:Cr}),T=new zn(R,L);c.add(T);const D=new wh(.7,32,32),V=new Da({color:61695,transparent:!0,opacity:.6,blending:Cr}),G=new zn(D,V);c.add(G);const k=(fe,Ae,ge,qe,Ve=.45)=>{const Xe=new Mh(fe-.015,fe+.015,128),K=new Da({color:Ae,side:di,transparent:!0,opacity:Ve,blending:Cr}),me=new zn(Xe,K);return me.rotation.x=ge,me.rotation.y=qe,me},Z=k(2.2,61695,Math.PI/3,.25,.5),B=k(2.5,10027263,-Math.PI/4,.4,.4),U=k(2.85,28915,Math.PI/6,-.3,.35);c.add(Z),c.add(B),c.add(U);const q={idle:{core:new Je(54527),ring:new Je(28915),pR:0,pG:.88,pB:1},listening:{core:new Je(16711807),ring:new Je(11141375),pR:1,pG:.05,pB:.55},thinking:{core:new Je(16755200),ring:new Je(16729088),pR:1,pG:.72,pB:.05},speaking:{core:new Je(65416),ring:new Je(54527),pR:0,pG:1,pB:.55}};let ne=0,ce=0,ue=0,Le=0;const Ye=fe=>{const Ae=fe.clientX/window.innerWidth*2-1,ge=-(fe.clientY/window.innerHeight)*2+1;ne=Ae*.35,ce=ge*.35};window.addEventListener("mousemove",Ye);const Be=()=>{o=window.innerWidth,l=window.innerHeight,h.aspect=o/l,h.updateProjectionMatrix(),f.setSize(o,l)};window.addEventListener("resize",Be);let Q=new C1,se;const ae=()=>{se=requestAnimationFrame(ae);const fe=Q.getElapsedTime(),Ae=i.current,ge=q[Ae]||q.idle;L.color.lerp(ge.core,.06),V.color.lerp(ge.core,.06),Z.material.color.lerp(ge.ring,.06),B.material.color.lerp(ge.core,.06),U.material.color.lerp(ge.ring,.06);const qe=Ae==="thinking"?2.8:Ae==="speaking"?1.7:Ae==="listening"?1.4:.8;y.rotation.y+=.004*qe,y.rotation.x+=.0018*qe,_.rotation.y-=6e-4,T.rotation.y-=.006*qe,T.rotation.x-=.0025*qe,Z.rotation.z+=.012*qe,B.rotation.z-=.014*qe,U.rotation.z+=.008*qe,Le+=(ne-Le)*.05,ue+=(ce-ue)*.05,c.rotation.y=Le,c.rotation.x=-ue;const Ve=p.attributes.position,Xe=p.attributes.color,K=Ve.array,me=Xe.array,he=Ae==="speaking"?8.5:Ae==="listening"?5.5:2,je=Ae==="speaking"?.28:Ae==="listening"?.2:.08;for(let Ce=0;Ce<u;Ce++){const ze=S[Ce*3],it=S[Ce*3+1],I=S[Ce*3+2],It=Math.sin(ze*2.8+it*2.2+fe*he)*Math.cos(I*2.2+fe*(he*.85)),rt=1+It*je;K[Ce*3]=ze*rt,K[Ce*3+1]=it*rt,K[Ce*3+2]=I*rt,me[Ce*3]=Zc.lerp(me[Ce*3],ge.pR+It*.12,.06),me[Ce*3]=Zc.lerp(me[Ce*3+1],ge.pG,.06),me[Ce*3+2]=Zc.lerp(me[Ce*3+2],ge.pB,.06)}Ve.needsUpdate=!0,Xe.needsUpdate=!0;const Ee=1+Math.sin(fe*(he*1.15))*(je*1.5);G.scale.set(Ee,Ee,Ee),f.render(c,h)};return ae(),()=>{cancelAnimationFrame(se),window.removeEventListener("mousemove",Ye),window.removeEventListener("resize",Be),f.dispose(),p.dispose(),x.dispose(),E.dispose(),C.dispose(),R.dispose(),L.dispose(),D.dispose(),V.dispose(),Z.geometry.dispose(),Z.material.dispose(),B.geometry.dispose(),B.material.dispose(),U.geometry.dispose(),U.material.dispose()}},[]);const r=()=>{switch(t){case"listening":return"VOICE ACTIVE • LISTENING...";case"thinking":return"NEURAL PROCESSING • REASONING...";case"speaking":return"SYNTHESIZING • SPEAKING...";default:return"SYSTEM ONLINE • READY"}},s=()=>{switch(t){case"listening":return"border-rose-500/60 shadow-rose-500/30 text-rose-300 glass-panel-glow";case"thinking":return"border-amber-500/60 shadow-amber-500/30 text-amber-300 glass-panel-glow";case"speaking":return"border-emerald-500/60 shadow-emerald-500/30 text-emerald-300 glass-panel-glow";default:return"border-cyan-500/40 shadow-cyan-500/20 text-cyan-300 glass-panel"}};return m.jsxs(m.Fragment,{children:[m.jsx("div",{ref:n,className:"fixed inset-0 w-full h-full pointer-events-none z-0 overflow-hidden"}),m.jsx("div",{className:`fixed inset-0 w-full h-full blur-[150px] opacity-25 pointer-events-none transition-all duration-1000 z-0 ${t==="listening"?"bg-rose-600":t==="thinking"?"bg-amber-600":t==="speaking"?"bg-emerald-600":"bg-cyan-600"}`}),m.jsxs("div",{onClick:e,className:`cursor-pointer z-10 flex items-center gap-3 px-6 py-2.5 rounded-full border text-xs font-mono tracking-wider transition-all duration-500 shadow-2xl hover:scale-105 ${s()}`,children:[m.jsx("span",{className:`w-2.5 h-2.5 rounded-full animate-pulse ${t==="listening"?"bg-rose-400":t==="thinking"?"bg-amber-400":t==="speaking"?"bg-emerald-400":"bg-cyan-400"}`}),m.jsxs("div",{className:"flex items-center gap-0.5 h-4",children:[m.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-1"}`}),m.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-2"}`}),m.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-3"}`}),m.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-2"}`}),m.jsx("span",{className:`w-0.5 rounded-full bg-current ${t!=="idle"?"audio-bar":"h-1"}`})]}),m.jsx("span",{className:"font-semibold",children:r()})]})]})};/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const TT=t=>t.replace(/([a-z0-9])([A-Z])/g,"$1-$2").toLowerCase(),ov=(...t)=>t.filter((e,n,i)=>!!e&&e.trim()!==""&&i.indexOf(e)===n).join(" ").trim();/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */var AT={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:2,strokeLinecap:"round",strokeLinejoin:"round"};/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const CT=j.forwardRef(({color:t="currentColor",size:e=24,strokeWidth:n=2,absoluteStrokeWidth:i,className:r="",children:s,iconNode:a,...o},l)=>j.createElement("svg",{ref:l,...AT,width:e,height:e,stroke:t,strokeWidth:i?Number(n)*24/Number(e):n,className:ov("lucide",r),...o},[...a.map(([c,h])=>j.createElement(c,h)),...Array.isArray(s)?s:[s]]));/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ge=(t,e)=>{const n=j.forwardRef(({className:i,...r},s)=>j.createElement(CT,{ref:s,iconNode:e,className:ov(`lucide-${TT(t)}`,i),...r}));return n.displayName=`${t}`,n};/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Eh=Ge("Activity",[["path",{d:"M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2",key:"169zse"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const RT=Ge("Bell",[["path",{d:"M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9",key:"1qo2s2"}],["path",{d:"M10.3 21a1.94 1.94 0 0 0 3.4 0",key:"qgo35s"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Qn=Ge("Check",[["path",{d:"M20 6 9 17l-5-5",key:"1gmf2c"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const $s=Ge("ChevronDown",[["path",{d:"m6 9 6 6 6-6",key:"qrunsl"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const NT=Ge("ChevronRight",[["path",{d:"m9 18 6-6-6-6",key:"mthhwq"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const lv=Ge("ChevronUp",[["path",{d:"m18 15-6-6-6 6",key:"153udz"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const bh=Ge("CircleAlert",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["line",{x1:"12",x2:"12",y1:"8",y2:"12",key:"1pkeuh"}],["line",{x1:"12",x2:"12.01",y1:"16",y2:"16",key:"4dfq90"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Th=Ge("CircleCheck",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"m9 12 2 2 4-4",key:"dzmm74"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const PT=Ge("ClipboardCheck",[["rect",{width:"8",height:"4",x:"8",y:"2",rx:"1",ry:"1",key:"tgr4d6"}],["path",{d:"M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2",key:"116196"}],["path",{d:"m9 14 2 2 4-4",key:"df797q"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const LT=Ge("Clock",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["polyline",{points:"12 6 12 12 16 14",key:"68esgv"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const DT=Ge("CloudSun",[["path",{d:"M12 2v2",key:"tus03m"}],["path",{d:"m4.93 4.93 1.41 1.41",key:"149t6j"}],["path",{d:"M20 12h2",key:"1q8mjw"}],["path",{d:"m19.07 4.93-1.41 1.41",key:"1shlcs"}],["path",{d:"M15.947 12.65a4 4 0 0 0-5.925-4.128",key:"dpwdj0"}],["path",{d:"M13 22H7a5 5 0 1 1 4.9-6H13a3 3 0 0 1 0 6Z",key:"s09mg5"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const IT=Ge("Copy",[["rect",{width:"14",height:"14",x:"8",y:"8",rx:"2",ry:"2",key:"17jyea"}],["path",{d:"M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2",key:"zix9uf"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ah=Ge("Cpu",[["rect",{width:"16",height:"16",x:"4",y:"4",rx:"2",key:"14l7u7"}],["rect",{width:"6",height:"6",x:"9",y:"9",rx:"1",key:"5aljv4"}],["path",{d:"M15 2v2",key:"13l42r"}],["path",{d:"M15 20v2",key:"15mkzm"}],["path",{d:"M2 15h2",key:"1gxd5l"}],["path",{d:"M2 9h2",key:"1bbxkp"}],["path",{d:"M20 15h2",key:"19e6y8"}],["path",{d:"M20 9h2",key:"19tzq7"}],["path",{d:"M9 2v2",key:"165o2o"}],["path",{d:"M9 20v2",key:"i2bqo8"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const UT=Ge("Crop",[["path",{d:"M6 2v14a2 2 0 0 0 2 2h14",key:"ron5a4"}],["path",{d:"M18 22V8a2 2 0 0 0-2-2H2",key:"7s9ehn"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const kT=Ge("EyeOff",[["path",{d:"M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49",key:"ct8e1f"}],["path",{d:"M14.084 14.158a3 3 0 0 1-4.242-4.242",key:"151rxh"}],["path",{d:"M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143",key:"13bj9a"}],["path",{d:"m2 2 20 20",key:"1ooewy"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const cv=Ge("Eye",[["path",{d:"M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0",key:"1nclc0"}],["circle",{cx:"12",cy:"12",r:"3",key:"1v7zrd"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const FT=Ge("FolderDown",[["path",{d:"M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z",key:"1kt360"}],["path",{d:"M12 10v6",key:"1bos4e"}],["path",{d:"m15 13-3 3-3-3",key:"6j2sf0"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const OT=Ge("FolderOpen",[["path",{d:"m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2",key:"usdka0"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const eo=Ge("Globe",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20",key:"13o1zl"}],["path",{d:"M2 12h20",key:"9i4pu4"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const BT=Ge("Key",[["path",{d:"m15.5 7.5 2.3 2.3a1 1 0 0 0 1.4 0l2.1-2.1a1 1 0 0 0 0-1.4L19 4",key:"g0fldk"}],["path",{d:"m21 2-9.6 9.6",key:"1j0ho8"}],["circle",{cx:"7.5",cy:"15.5",r:"5.5",key:"yqb3hr"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const tl=Ge("LoaderCircle",[["path",{d:"M21 12a9 9 0 1 1-6.219-8.56",key:"13zald"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const zT=Ge("Lock",[["rect",{width:"18",height:"11",x:"3",y:"11",rx:"2",ry:"2",key:"1w4ew1"}],["path",{d:"M7 11V7a5 5 0 0 1 10 0v4",key:"fwvmzm"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const VT=Ge("Maximize2",[["polyline",{points:"15 3 21 3 21 9",key:"mznyad"}],["polyline",{points:"9 21 3 21 3 15",key:"1avn1i"}],["line",{x1:"21",x2:"14",y1:"3",y2:"10",key:"ota7mn"}],["line",{x1:"3",x2:"10",y1:"21",y2:"14",key:"1atl0r"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const HT=Ge("MessageSquare",[["path",{d:"M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z",key:"1lielz"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const uv=Ge("MicOff",[["line",{x1:"2",x2:"22",y1:"2",y2:"22",key:"a6p6uj"}],["path",{d:"M18.89 13.23A7.12 7.12 0 0 0 19 12v-2",key:"80xlxr"}],["path",{d:"M5 10v2a7 7 0 0 0 12 5",key:"p2k8kg"}],["path",{d:"M15 9.34V5a3 3 0 0 0-5.68-1.33",key:"1gzdoj"}],["path",{d:"M9 9v3a3 3 0 0 0 5.12 2.12",key:"r2i35w"}],["line",{x1:"12",x2:"12",y1:"19",y2:"22",key:"x3vr5v"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Zl=Ge("Mic",[["path",{d:"M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z",key:"131961"}],["path",{d:"M19 10v2a7 7 0 0 1-14 0v-2",key:"1vc78b"}],["line",{x1:"12",x2:"12",y1:"19",y2:"22",key:"x3vr5v"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Jm=Ge("Minimize2",[["polyline",{points:"4 14 10 14 10 20",key:"11kfnr"}],["polyline",{points:"20 10 14 10 14 4",key:"rlmsce"}],["line",{x1:"14",x2:"21",y1:"10",y2:"3",key:"o5lafz"}],["line",{x1:"3",x2:"10",y1:"21",y2:"14",key:"1atl0r"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const GT=Ge("MousePointer",[["path",{d:"M12.586 12.586 19 19",key:"ea5xo7"}],["path",{d:"M3.688 3.037a.497.497 0 0 0-.651.651l6.5 15.999a.501.501 0 0 0 .947-.062l1.569-6.083a2 2 0 0 1 1.448-1.479l6.124-1.579a.5.5 0 0 0 .063-.947z",key:"277e5u"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const e0=Ge("Pause",[["rect",{x:"14",y:"4",width:"4",height:"16",rx:"1",key:"zuxfzm"}],["rect",{x:"6",y:"4",width:"4",height:"16",rx:"1",key:"1okwgv"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const t0=Ge("Pencil",[["path",{d:"M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z",key:"1a8usu"}],["path",{d:"m15 5 4 4",key:"1mk7zo"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const dv=Ge("Play",[["polygon",{points:"6 3 20 12 6 21 6 3",key:"1oa8hb"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const to=Ge("Plus",[["path",{d:"M5 12h14",key:"1ays0h"}],["path",{d:"M12 5v14",key:"s699le"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const WT=Ge("RotateCw",[["path",{d:"M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8",key:"1p45f6"}],["path",{d:"M21 3v5h-5",key:"1q7to0"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const jT=Ge("Search",[["circle",{cx:"11",cy:"11",r:"8",key:"4ej97u"}],["path",{d:"m21 21-4.3-4.3",key:"1qie3q"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const fv=Ge("Send",[["path",{d:"M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z",key:"1ffxy3"}],["path",{d:"m21.854 2.147-10.94 10.939",key:"12cjpa"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ji=Ge("Server",[["rect",{width:"20",height:"8",x:"2",y:"2",rx:"2",ry:"2",key:"ngkwjq"}],["rect",{width:"20",height:"8",x:"2",y:"14",rx:"2",ry:"2",key:"iecqi9"}],["line",{x1:"6",x2:"6.01",y1:"6",y2:"6",key:"16zg32"}],["line",{x1:"6",x2:"6.01",y1:"18",y2:"18",key:"nzw8ys"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const XT=Ge("SlidersHorizontal",[["line",{x1:"21",x2:"14",y1:"4",y2:"4",key:"obuewd"}],["line",{x1:"10",x2:"3",y1:"4",y2:"4",key:"1q6298"}],["line",{x1:"21",x2:"12",y1:"12",y2:"12",key:"1iu8h1"}],["line",{x1:"8",x2:"3",y1:"12",y2:"12",key:"ntss68"}],["line",{x1:"21",x2:"16",y1:"20",y2:"20",key:"14d8ph"}],["line",{x1:"12",x2:"3",y1:"20",y2:"20",key:"m0wm8r"}],["line",{x1:"14",x2:"14",y1:"2",y2:"6",key:"14e1ph"}],["line",{x1:"8",x2:"8",y1:"10",y2:"14",key:"1i6ji0"}],["line",{x1:"16",x2:"16",y1:"18",y2:"22",key:"1lctlv"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Xr=Ge("Sparkles",[["path",{d:"M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z",key:"4pj2yx"}],["path",{d:"M20 3v4",key:"1olli1"}],["path",{d:"M22 5h-4",key:"1gvqau"}],["path",{d:"M4 17v2",key:"vumght"}],["path",{d:"M5 18H3",key:"zchphs"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const hv=Ge("Square",[["rect",{width:"18",height:"18",x:"3",y:"3",rx:"2",key:"afitv7"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const $T=Ge("Tag",[["path",{d:"M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z",key:"vktsd0"}],["circle",{cx:"7.5",cy:"7.5",r:".5",fill:"currentColor",key:"kqv944"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const qT=Ge("Target",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["circle",{cx:"12",cy:"12",r:"6",key:"1vlfrh"}],["circle",{cx:"12",cy:"12",r:"2",key:"1c9p78"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const n0=Ge("Terminal",[["polyline",{points:"4 17 10 11 4 5",key:"akl6gq"}],["line",{x1:"12",x2:"20",y1:"19",y2:"19",key:"q2wloq"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ff=Ge("Timer",[["line",{x1:"10",x2:"14",y1:"2",y2:"2",key:"14vaq8"}],["line",{x1:"12",x2:"15",y1:"14",y2:"11",key:"17fdiu"}],["circle",{cx:"12",cy:"14",r:"8",key:"1e1u0o"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const pv=Ge("Trash2",[["path",{d:"M3 6h18",key:"d0wm0j"}],["path",{d:"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6",key:"4alrt4"}],["path",{d:"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2",key:"v07s0e"}],["line",{x1:"10",x2:"10",y1:"11",y2:"17",key:"1uufr5"}],["line",{x1:"14",x2:"14",y1:"11",y2:"17",key:"xtxkd"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const YT=Ge("TriangleAlert",[["path",{d:"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3",key:"wmoenq"}],["path",{d:"M12 9v4",key:"juzpu7"}],["path",{d:"M12 17h.01",key:"p32p05"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const KT=Ge("Undo2",[["path",{d:"M9 14 4 9l5-5",key:"102s5s"}],["path",{d:"M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5a5.5 5.5 0 0 1-5.5 5.5H11",key:"f3b9sd"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ch=Ge("Volume2",[["path",{d:"M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z",key:"uqj9uw"}],["path",{d:"M16 9a5 5 0 0 1 0 6",key:"1q6k2b"}],["path",{d:"M19.364 18.364a9 9 0 0 0 0-12.728",key:"ijwkga"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ZT=Ge("Wrench",[["path",{d:"M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z",key:"cbrjhi"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ni=Ge("X",[["path",{d:"M18 6 6 18",key:"1bl5f8"}],["path",{d:"m6 6 12 12",key:"d8bk6v"}]]);/**
 * @license lucide-react v0.454.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const i0=Ge("Zap",[["path",{d:"M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z",key:"1xq2db"}]]),QT={idle:"from-cyan-400/80 to-blue-500/80 shadow-[0_0_16px_rgba(34,211,238,0.45)]",listening:"from-rose-400 to-cyan-400 shadow-[0_0_20px_rgba(244,63,94,0.65)]",thinking:"from-amber-400 to-cyan-400 shadow-[0_0_18px_rgba(245,158,11,0.6)] animate-spin",speaking:"from-emerald-400 to-cyan-400 shadow-[0_0_20px_rgba(16,185,129,0.65)]"},JT={idle:"FRIDAY",listening:"Listening...",thinking:"Thinking...",speaking:"Speaking..."},e2=({state:t,isVoiceActive:e,isStandby:n=!1,audioLevel:i,transcript:r,latestReply:s="",isPopupOpen:a,currentVoice:o,isVoicePickerOpen:l=!1,onToggleVoicePicker:c,onToggleMic:h,onPttHold:f,onPttRelease:u,onStop:p,onTogglePopup:g,onOpenHud:S})=>{const v=Math.min(1,Math.max(0,i*12)),d=r||(e&&t==="idle"?'Listening ("Friday")':JT[t]),x=[.55,.85,1,.85,.55],y=j.useRef(!1),M=b=>{if(b.button!==0||b.target.closest('[data-no-drag="true"]'))return;y.current=!1;let _=b.screenX,R=b.screenY;const L=D=>{var k,Z;const V=D.screenX-_,G=D.screenY-R;(Math.abs(V)>=2||Math.abs(G)>=2)&&(y.current=!0,_=D.screenX,R=D.screenY,(Z=(k=window.electronAPI)==null?void 0:k.moveWindowBy)==null||Z.call(k,V,G))},T=()=>{window.removeEventListener("pointermove",L),window.removeEventListener("pointerup",T),setTimeout(()=>{y.current=!1},50)};window.addEventListener("pointermove",L),window.addEventListener("pointerup",T)},E=()=>{y.current||g()};return m.jsxs("div",{onPointerDown:M,className:`friday-glass-capsule relative overflow-hidden flex items-center justify-between gap-2.5 w-[352px] h-[64px] px-3 rounded-full border select-none cursor-grab active:cursor-grabbing transition-all duration-300 ${n&&t==="idle"?"border-indigo-400/25 opacity-85":t==="thinking"?"border-amber-400/45":"border-cyan-400/30"}`,children:[t==="thinking"&&m.jsx("div",{className:"pointer-events-none absolute inset-x-0 top-0 h-[2px] overflow-hidden",children:m.jsx("div",{className:"friday-thinking-sweep h-full w-1/2 bg-gradient-to-r from-transparent via-amber-400/90 to-transparent"})}),m.jsxs("button",{type:"button",onClick:E,title:a?"Drag to move · Click to collapse":"Drag to move · Click to expand",className:"relative flex items-center justify-center w-10 h-10 rounded-full shrink-0 group focus:outline-none",children:[m.jsx("span",{className:`absolute inset-0 rounded-full bg-gradient-to-tr opacity-85 transition-transform duration-150 ${QT[t]}`,style:{transform:`scale(${t==="listening"?1+v*.22:t==="speaking"?1.08:1})`}}),m.jsx("span",{className:"relative z-10 flex items-center justify-center gap-[2.5px] w-8 h-8 rounded-full bg-slate-950/90 border border-white/10",children:x.map((b,C)=>{const _=t==="listening"?Math.max(4,Math.round(4+v*14*b)):t==="speaking"?Math.round(6+10*b):t==="thinking"?8:Math.round(4+3*b);return m.jsx("span",{className:`w-[2.5px] rounded-full transition-[height,background-color] duration-150 ease-[cubic-bezier(0.4,0,0.2,1)] ${t==="listening"?"bg-rose-400":t==="speaking"?"bg-emerald-400 audio-bar":t==="thinking"?"bg-amber-400 animate-pulse":n?"bg-indigo-300/60":"bg-cyan-400/80"}`,style:t==="speaking"?void 0:{height:`${_}px`}},C)})})]}),m.jsxs("button",{type:"button",onClick:E,className:"flex-1 min-w-0 text-left px-1 focus:outline-none",title:"Drag to move · Click to toggle FRIDAY popup",children:[m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsx("span",{className:`w-1.5 h-1.5 rounded-full shrink-0 ${t==="listening"?"bg-rose-400 animate-ping":t==="speaking"?"bg-emerald-400 animate-pulse":t==="thinking"?"bg-amber-400 animate-pulse":"bg-cyan-400"}`}),m.jsx("span",{className:"text-xs font-mono font-medium text-slate-100 truncate",children:n&&t==="idle"?'Standby · Say "Friday"':d})]}),m.jsx("div",{className:"text-[10px] font-mono text-slate-400 truncate transition-opacity duration-200",children:!a&&s?s:a?"Ctrl+Alt+F to collapse":"Ctrl+Alt+Space voice · Drag to move"})]}),m.jsxs("div",{"data-no-drag":"true",className:"flex items-center gap-1.5 shrink-0",children:[(t==="speaking"||t==="thinking")&&m.jsx("button",{type:"button",onClick:p,title:"Stop",className:"p-2 rounded-full bg-rose-500/20 border border-rose-500/50 text-rose-300 hover:bg-rose-500/30 transition-colors",children:m.jsx(hv,{className:"w-3.5 h-3.5 fill-current"})}),c&&m.jsx("button",{type:"button",onClick:c,title:`Select voice (current: ${(o||"en-GB-SoniaNeural").replace(/^en-[A-Z]{2}-/,"").replace(/MultilingualNeural|ExpressiveNeural|Neural/,"")})`,className:`p-2 rounded-full border transition-colors ${l?"bg-emerald-500/20 border-emerald-400 text-emerald-300":"bg-slate-900/90 border-slate-700 text-slate-300 hover:text-emerald-300 hover:border-emerald-500/50"}`,children:m.jsx(Ch,{className:"w-3.5 h-3.5"})}),m.jsx("button",{type:"button",onClick:h,onMouseDown:f,onMouseUp:u,onTouchStart:f,onTouchEnd:u,title:e?"Mute Voice (or hold to Push-to-Talk)":"Activate Voice (or hold to Push-to-Talk)",className:`p-2 rounded-full border transition-all ${e?"bg-rose-500/25 border-rose-400 text-rose-300 shadow-[0_0_12px_rgba(244,63,94,0.4)]":"bg-slate-900/90 border-slate-700 text-slate-300 hover:text-white hover:border-cyan-500/50"}`,children:e?m.jsx(Zl,{className:"w-3.5 h-3.5"}):m.jsx(uv,{className:"w-3.5 h-3.5"})}),a&&S&&m.jsx("button",{type:"button",onClick:S,title:"Expand to Full HUD",className:"p-2 rounded-full bg-slate-900/90 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors",children:m.jsx(VT,{className:"w-3.5 h-3.5"})}),m.jsx("button",{type:"button",onClick:g,title:a?"Collapse to Capsule":"Open Popup",className:"p-2 rounded-full bg-slate-900/90 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors",children:a?m.jsx($s,{className:"w-3.5 h-3.5"}):m.jsx(lv,{className:"w-3.5 h-3.5"})})]})]})},Tn=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t};let Ts=null,pa=null;async function yi(t=!1){return!t&&Ts?Ts:pa||(pa=fetch(`${Tn()}/api/session/token`).then(e=>e.ok?e.json():null).then(e=>(Ts=(e==null?void 0:e.token)||null,Ts)).catch(()=>null).finally(()=>{pa=null}),pa)}async function en(t,e){let n=await yi();const i={"Content-Type":"application/json"};n&&(i["X-Friday-Token"]=n);let r=await fetch(`${Tn()}${t}`,{method:"POST",headers:i,body:JSON.stringify(e)});return(r.status===401||r.status===403)&&(Ts=null,n=await yi(!0),n&&(i["X-Friday-Token"]=n),r=await fetch(`${Tn()}${t}`,{method:"POST",headers:i,body:JSON.stringify(e)})),r}async function yl(t){let e=await yi();const n={};e&&(n["X-Friday-Token"]=e);let i=await fetch(`${Tn()}${t}`,{method:"DELETE",headers:n});return(i.status===401||i.status===403)&&(Ts=null,e=await yi(!0),e&&(n["X-Friday-Token"]=e),i=await fetch(`${Tn()}${t}`,{method:"DELETE",headers:n})),i}async function t2(t=!1){const e=Tn().replace(/^http/,"ws"),n=await yi(t);return n?`${e}/ws?token=${encodeURIComponent(n)}`:`${e}/ws`}function hf(t=!1){const e=Tn();yi().then(n=>{const i={"Content-Type":"application/json"};n&&(i["X-Friday-Token"]=n),fetch(`${e}/api/tts/stop${t?"?cancel_task=true":""}`,{method:"POST",headers:i}).catch(()=>{})})}const n2=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},i2=({isOpen:t,onClose:e,onProviderSaved:n,onActivateProvider:i,currentProvider:r})=>{const[s,a]=j.useState(null),[o,l]=j.useState(""),[c,h]=j.useState(""),[f,u]=j.useState(""),[p,g]=j.useState(""),[S,v]=j.useState([]),[d,x]=j.useState(""),[y,M]=j.useState(!1),[E,b]=j.useState(!1),[C,_]=j.useState(null),[R,L]=j.useState(!1),[T,D]=j.useState([]),[V,G]=j.useState(!1),[k,Z]=j.useState(null),[B,U]=j.useState(null),[q,ne]=j.useState(null),[ce,ue]=j.useState({}),Le=j.useRef(null),Ye=K=>{ne(K),setTimeout(()=>ne(null),3500)},Be=async()=>{G(!0);try{const me=await(await fetch(`${n2()}/api/custom-providers`)).json();me.success&&me.providers&&D(me.providers)}catch(K){console.error("Failed to load custom providers:",K)}finally{G(!1)}};if(j.useEffect(()=>{t&&(Be(),_(null))},[t]),!t||typeof document>"u")return null;const Q=()=>{a(null),l(""),h(""),u(""),g(""),v([]),x(""),_(null)},se=K=>{a(K),l(K.name),h(K.base_url),g(K.model_name);const me=K.models&&K.models.length>0?[...K.models]:[K.model_name];v(me),u(""),_(null),Le.current&&Le.current.scrollIntoView({behavior:"smooth",block:"start"})},ae=async()=>{if(!c.trim()){_({success:!1,error:"Please enter a Base URL."});return}b(!0),_(null);try{const me=await(await en("/api/custom-providers/test",{base_url:c.trim(),api_key:f.trim()||void 0,model_name:p.trim()||void 0})).json();if(_(me),me.success&&me.models_found&&me.models_found.length>0){const he=me.models_found,je=Array.from(new Set([...S,...he]));v(je),p.trim()||g(he[0])}}catch(K){_({success:!1,error:`Network error: ${K.message||K}`})}finally{b(!1)}},fe=()=>{const K=d.trim();K&&(S.includes(K)||(v([...S,K]),p.trim()||g(K)),x(""))},Ae=K=>{const me=S.filter(he=>he!==K);v(me),p===K&&g(me.length>0?me[0]:"")},ge=async(K=!1)=>{if(!o.trim()){alert('Please provide a provider name (e.g. "LM Studio" or "Together AI").');return}if(!c.trim()){alert('Please provide an endpoint Base URL (e.g. "http://localhost:1234/v1").');return}const me=p.trim()||(S.length>0?S[0]:"");if(!me){alert("Please provide or select at least one Model ID/Name.");return}L(!0);try{const he={name:o.trim(),base_url:c.trim(),model_name:me,models:S.length>0?S:[me]};s?(he.id=s.id,he.api_key=f.trim()?f.trim():"__KEEP_EXISTING__"):he.api_key=f.trim()||void 0;const Ee=await(await en("/api/custom-providers",he)).json();Ee.success?(Ye(s?`Successfully updated "${o.trim()}"!`:`Successfully added "${o.trim()}"!`),await Be(),n&&n(),K&&i?(i(me,`custom:${Ee.provider.id}`),e()):Q()):alert(Ee.error||"Failed to save provider.")}catch(he){alert(`Save error: ${he.message||he}`)}finally{L(!1)}},qe=async(K,me)=>{var he;U(K);try{const Ee=await(await en(`/api/custom-providers/${K}/refresh-models`,{})).json();Ee.success?(Ye(`Refreshed ${((he=Ee.models_found)==null?void 0:he.length)||0} models for ${me}!`),await Be(),n&&n(),s&&s.id===K&&v(Ee.models_found||[])):alert(Ee.error||"Failed to refresh models.")}catch(je){alert(`Refresh error: ${je.message||je}`)}finally{U(null)}},Ve=async(K,me)=>{if(confirm(`Delete custom provider "${me}"?`)){Z(K);try{const je=await(await yl(`/api/custom-providers/${K}`)).json();je.success?(Ye(`Deleted "${me}".`),s&&s.id===K&&Q(),await Be(),n&&n()):alert(je.error||"Failed to delete provider.")}catch(he){alert(`Delete error: ${he.message||he}`)}finally{Z(null)}}},Xe=m.jsx("div",{className:"fixed inset-0 z-[99999] flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200 font-mono",style:{zIndex:99999},onClick:e,children:m.jsxs("div",{className:"relative w-full max-w-3xl max-h-[92vh] flex flex-col rounded-3xl bg-slate-950/95 border border-emerald-500/40 shadow-2xl shadow-emerald-950/50 text-slate-100 overflow-hidden",style:{zIndex:1e5},onClick:K=>K.stopPropagation(),children:[q&&m.jsxs("div",{className:"absolute top-3 left-1/2 -translate-x-1/2 z-50 px-4 py-1.5 rounded-full bg-emerald-500 text-slate-950 font-bold text-xs shadow-xl flex items-center gap-1.5 animate-in fade-in slide-in-from-top-2",children:[m.jsx(Th,{className:"w-3.5 h-3.5"}),m.jsx("span",{children:q})]}),m.jsxs("div",{className:"flex items-center justify-between px-6 py-4 border-b border-emerald-500/20 bg-slate-900/60 flex-shrink-0",children:[m.jsxs("div",{className:"flex items-center gap-3",children:[m.jsx("div",{className:"p-2 rounded-xl bg-emerald-950/80 border border-emerald-500/40 text-emerald-400 shadow-md shadow-emerald-950/40",children:m.jsx(Ji,{className:"w-5 h-5"})}),m.jsxs("div",{children:[m.jsxs("h2",{className:"text-sm font-bold text-white tracking-wide uppercase flex items-center gap-2",children:[m.jsx("span",{children:"Custom OpenAI Endpoints"}),m.jsx("span",{className:"text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30",children:"OPENAI-COMPATIBLE"})]}),m.jsx("p",{className:"text-[11px] text-slate-400 font-sans",children:"Connect LM Studio, vLLM, Ollama, Together AI, DeepSeek, or any OpenAI-compatible server."})]})]}),m.jsx("button",{onClick:e,className:"p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors",children:m.jsx(ni,{className:"w-5 h-5"})})]}),m.jsxs("div",{className:"flex-1 overflow-y-auto p-6 space-y-6",children:[m.jsxs("div",{ref:Le,className:`p-4 rounded-2xl transition-all duration-200 border ${s?"bg-emerald-950/20 border-emerald-500/60 shadow-lg shadow-emerald-950/30":"bg-slate-900/50 border-slate-800"} space-y-4`,children:[m.jsxs("div",{className:"flex items-center justify-between",children:[m.jsx("div",{className:"text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-2",children:s?m.jsxs(m.Fragment,{children:[m.jsx(t0,{className:"w-3.5 h-3.5 text-emerald-400"}),m.jsxs("span",{children:["Edit Endpoint: ",m.jsx("strong",{className:"text-white",children:s.name})]})]}):m.jsxs(m.Fragment,{children:[m.jsx(Xr,{className:"w-3.5 h-3.5 text-emerald-400"}),m.jsx("span",{children:"Configure New Endpoint"})]})}),s&&m.jsxs("button",{type:"button",onClick:Q,className:"px-2 py-0.5 rounded-lg text-[10px] text-slate-400 hover:text-white hover:bg-slate-800 flex items-center gap-1 border border-slate-700 transition-colors",children:[m.jsx(KT,{className:"w-3 h-3"}),m.jsx("span",{children:"Cancel Edit"})]})]}),m.jsxs("div",{className:"grid grid-cols-1 md:grid-cols-2 gap-3.5",children:[m.jsxs("div",{children:[m.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider mb-1",children:"Provider Name *"}),m.jsxs("div",{className:"relative",children:[m.jsx("input",{type:"text",placeholder:"e.g. LM Studio, Together AI, vLLM",value:o,onChange:K=>l(K.target.value),className:"w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),m.jsx(Ji,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"})]})]}),m.jsxs("div",{children:[m.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider mb-1",children:"Primary / Default Model ID *"}),m.jsxs("div",{className:"relative",children:[m.jsx("input",{type:"text",placeholder:"e.g. local-model, llama-3.3-70b",value:p,onChange:K=>{g(K.target.value),K.target.value.trim()&&!S.includes(K.target.value.trim())&&v([K.target.value.trim(),...S])},className:"w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),m.jsx(Ah,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"})]})]}),m.jsxs("div",{className:"md:col-span-2",children:[m.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider mb-1",children:"Base URL (OpenAI-compatible) *"}),m.jsxs("div",{className:"relative",children:[m.jsx("input",{type:"text",placeholder:"e.g. http://localhost:1234/v1 or https://api.together.xyz/v1",value:c,onChange:K=>h(K.target.value),className:"w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),m.jsx(eo,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"})]})]}),m.jsxs("div",{className:"md:col-span-2",children:[m.jsxs("div",{className:"flex items-center justify-between mb-1",children:[m.jsx("label",{className:"block text-[10px] text-slate-400 uppercase tracking-wider",children:"API Key (Optional for local servers)"}),s&&s.has_api_key&&m.jsxs("span",{className:"text-[10px] text-emerald-400 flex items-center gap-1",children:[m.jsx(Qn,{className:"w-3 h-3"}),m.jsxs("span",{children:["Existing API key stored: ",s.masked_key||"Configured"]})]})]}),m.jsxs("div",{className:"relative",children:[m.jsx("input",{type:y?"text":"password",placeholder:s&&s.has_api_key?"Leave blank to keep existing key, or type new key to replace":"sk-...",value:f,onChange:K=>u(K.target.value),className:"w-full pl-8 pr-10 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"}),m.jsx(BT,{className:"w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5"}),m.jsx("button",{type:"button",onClick:()=>M(!y),className:"absolute right-2.5 top-2 text-slate-500 hover:text-slate-300",children:y?m.jsx(kT,{className:"w-4 h-4"}):m.jsx(cv,{className:"w-4 h-4"})})]})]})]}),C&&m.jsxs("div",{className:`p-3 rounded-xl text-xs flex flex-col gap-1 border ${C.success?"bg-emerald-950/40 border-emerald-500/40 text-emerald-300":"bg-rose-950/40 border-rose-500/40 text-rose-300"}`,children:[m.jsxs("div",{className:"flex items-center gap-2 font-semibold",children:[C.success?m.jsx(Qn,{className:"w-4 h-4 text-emerald-400"}):m.jsx(bh,{className:"w-4 h-4 text-rose-400"}),m.jsx("span",{children:C.message||C.error})]}),C.models_found&&C.models_found.length>0&&m.jsxs("div",{className:"mt-1 pt-1.5 border-t border-emerald-500/20 text-[10px]",children:[m.jsxs("div",{className:"flex items-center justify-between mb-1",children:[m.jsxs("span",{className:"text-slate-400 font-medium",children:["Discovered ",C.models_found.length," model(s) on endpoint:"]}),m.jsx("button",{type:"button",onClick:()=>{const K=Array.from(new Set([...S,...C.models_found]));v(K)},className:"text-emerald-400 hover:text-emerald-300 underline font-semibold",children:"Add all to models list"})]}),m.jsx("div",{className:"flex flex-wrap gap-1 max-h-24 overflow-y-auto custom-scrollbar pt-1",children:C.models_found.map(K=>m.jsxs("button",{type:"button",onClick:()=>{g(K),S.includes(K)||v([...S,K])},className:`px-1.5 py-0.5 rounded text-[10px] border transition-colors flex items-center gap-1 ${p===K?"bg-emerald-500 text-slate-950 border-emerald-400 font-bold":"bg-emerald-900/60 hover:bg-emerald-800 text-emerald-200 border-emerald-500/30"}`,children:[m.jsx("span",{children:K}),p===K&&m.jsx(Qn,{className:"w-2.5 h-2.5"})]},K))})]})]}),m.jsxs("div",{className:"p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-2",children:[m.jsxs("div",{className:"flex items-center justify-between text-[11px]",children:[m.jsxs("span",{className:"font-bold text-slate-300 uppercase tracking-wider flex items-center gap-1.5",children:[m.jsx($T,{className:"w-3 h-3 text-cyan-400"}),m.jsxs("span",{children:["Models in Neural Engine Dropdown (",S.length,")"]})]}),m.jsx("span",{className:"text-[10px] text-slate-500",children:"Click model to set as default"})]}),m.jsxs("div",{className:"flex flex-wrap gap-1.5 min-h-8 p-1.5 rounded-lg bg-slate-900/80 border border-slate-800",children:[S.length===0&&m.jsx("span",{className:"text-[10px] text-slate-500 italic p-1",children:'No models added yet. Run "Test Connection" or type model IDs below.'}),S.map(K=>{const me=p===K;return m.jsxs("div",{className:`group flex items-center gap-1.5 pl-2 pr-1 py-0.5 rounded-lg text-[10px] border transition-all ${me?"bg-emerald-950/90 border-emerald-500 text-emerald-200 font-semibold shadow-sm shadow-emerald-950":"bg-slate-800/80 border-slate-700 text-slate-300 hover:border-slate-500"}`,children:[m.jsxs("button",{type:"button",onClick:()=>g(K),title:"Click to set as primary/default model",className:"flex items-center gap-1 text-left",children:[m.jsx("span",{children:K}),me&&m.jsx("span",{className:"text-[8px] px-1 rounded bg-emerald-500 text-slate-950 font-bold uppercase tracking-wider",children:"DEFAULT"})]}),m.jsx("button",{type:"button",onClick:he=>{he.stopPropagation(),Ae(K)},className:"p-0.5 rounded text-slate-400 hover:text-rose-400 hover:bg-rose-950/40 transition-colors",title:"Remove model from dropdown",children:m.jsx(ni,{className:"w-3 h-3"})})]},K)})]}),m.jsxs("div",{className:"flex items-center gap-2 pt-1",children:[m.jsx("input",{type:"text",value:d,onChange:K=>x(K.target.value),onKeyDown:K=>{K.key==="Enter"&&(K.preventDefault(),fe())},placeholder:"Add custom model ID (e.g. mistral-nemo, llama-3.1-8b)",className:"flex-1 bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1 text-[11px] text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyan-500"}),m.jsxs("button",{type:"button",onClick:fe,disabled:!d.trim(),className:"px-2.5 py-1 rounded-lg border border-cyan-500/40 bg-cyan-950/60 hover:bg-cyan-900 text-cyan-300 text-[10px] font-semibold flex items-center gap-1 transition-all disabled:opacity-40",children:[m.jsx(to,{className:"w-3 h-3"}),m.jsx("span",{children:"Add Model"})]})]})]}),m.jsxs("div",{className:"flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800",children:[m.jsxs("button",{type:"button",onClick:ae,disabled:E||!c.trim(),className:"px-3.5 py-1.5 rounded-xl border border-cyan-500/40 bg-cyan-950/40 hover:bg-cyan-900/60 text-cyan-300 text-xs flex items-center gap-1.5 transition-all disabled:opacity-50",children:[E?m.jsx(tl,{className:"w-3.5 h-3.5 animate-spin"}):m.jsx(eo,{className:"w-3.5 h-3.5"}),m.jsx("span",{children:E?"Pinging Endpoint...":"Test Connection"})]}),m.jsxs("div",{className:"flex items-center gap-2",children:[m.jsx("button",{type:"button",onClick:()=>ge(!1),disabled:R||!o.trim()||!c.trim()||!p.trim()&&S.length===0,className:"px-3.5 py-1.5 rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs transition-all disabled:opacity-50",children:R?m.jsx(tl,{className:"w-3.5 h-3.5 animate-spin"}):s?"Update Endpoint":"Save Endpoint"}),m.jsxs("button",{type:"button",onClick:()=>ge(!0),disabled:R||!o.trim()||!c.trim()||!p.trim()&&S.length===0,className:"px-4 py-1.5 rounded-xl border border-emerald-500/60 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs flex items-center gap-1.5 shadow-lg shadow-emerald-950/60 transition-all disabled:opacity-50",children:[m.jsx(dv,{className:"w-3.5 h-3.5 fill-current"}),m.jsx("span",{children:s?"Update & Activate":"Save & Activate"})]})]})]})]}),m.jsxs("div",{className:"space-y-3",children:[m.jsxs("div",{className:"text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center justify-between",children:[m.jsxs("span",{children:["Configured Endpoints (",T.length,")"]}),V&&m.jsx(tl,{className:"w-3 h-3 animate-spin text-emerald-400"})]}),T.length===0&&!V&&m.jsx("div",{className:"text-center py-8 text-slate-500 text-xs rounded-2xl border border-dashed border-slate-800",children:"No custom endpoints configured yet. Configure one above to expose its models in the Neural Engine menu."}),m.jsx("div",{className:"space-y-2.5",children:T.map(K=>{const me=r===`custom:${K.id}`||r===K.id,he=(s==null?void 0:s.id)===K.id,je=K.models&&K.models.length>0?K.models:[K.model_name];return m.jsx("div",{className:`p-3.5 rounded-2xl border transition-all ${he?"bg-emerald-950/40 border-emerald-500 text-emerald-100 shadow-md shadow-emerald-950/40 ring-1 ring-emerald-500/50":me?"bg-emerald-950/30 border-emerald-500/50 text-emerald-200":"bg-slate-900/40 border-slate-800/80 text-slate-300 hover:border-slate-700"}`,children:m.jsxs("div",{className:"flex items-start justify-between gap-3",children:[m.jsxs("div",{className:"flex-1 min-w-0",children:[m.jsxs("div",{className:"flex flex-wrap items-center gap-2",children:[m.jsx("span",{className:"font-bold text-xs text-white",children:K.name}),m.jsxs("span",{className:"text-[9px] px-1.5 py-0.2 rounded bg-slate-800 text-slate-300 border border-slate-700",children:[je.length," model",je.length===1?"":"s"]}),me&&m.jsx("span",{className:"text-[9px] px-1.5 py-0.2 rounded bg-emerald-500 text-slate-950 font-bold",children:"ACTIVE"}),he&&m.jsx("span",{className:"text-[9px] px-1.5 py-0.2 rounded bg-cyan-500/20 text-cyan-300 border border-cyan-500/40",children:"CURRENTLY EDITING"})]}),m.jsxs("div",{className:"text-[10px] text-slate-500 truncate mt-0.5",children:[K.base_url," • ",K.has_api_key?"API Key secured":"No Auth"]}),m.jsx("div",{className:"mt-2",children:m.jsxs("div",{className:"flex flex-wrap gap-1 items-center",children:[(ce[K.id]||je.length<=4?je:je.slice(0,3)).map(Ee=>m.jsxs("span",{className:`text-[9px] px-1.5 py-0.5 rounded border font-mono ${Ee===K.model_name?"bg-emerald-900/70 text-emerald-200 border-emerald-500/40 font-semibold":"bg-slate-950 text-slate-400 border-slate-800"}`,children:[Ee,Ee===K.model_name&&" (default)"]},Ee)),je.length>4&&m.jsx("button",{type:"button",onClick:()=>ue(Ee=>({...Ee,[K.id]:!Ee[K.id]})),className:"text-[9px] px-2 py-0.5 rounded bg-slate-800/80 hover:bg-slate-700 text-emerald-300 border border-slate-700 hover:border-emerald-500/40 transition-colors font-mono flex items-center gap-1",children:ce[K.id]?m.jsxs(m.Fragment,{children:[m.jsx($s,{className:"w-2.5 h-2.5 rotate-180"}),m.jsx("span",{children:"collapse"})]}):m.jsxs(m.Fragment,{children:[m.jsx($s,{className:"w-2.5 h-2.5"}),m.jsxs("span",{children:["+",je.length-3," more"]})]})})]})})]}),m.jsxs("div",{className:"flex items-center gap-1.5 flex-shrink-0",children:[m.jsx("button",{type:"button",onClick:()=>qe(K.id,K.name),disabled:B===K.id,className:"p-1.5 rounded-lg text-slate-400 hover:text-cyan-300 hover:bg-cyan-950/40 transition-colors border border-transparent hover:border-cyan-500/30",title:"Refresh models from endpoint",children:m.jsx(WT,{className:`w-3.5 h-3.5 ${B===K.id?"animate-spin text-cyan-400":""}`})}),m.jsx("button",{type:"button",onClick:()=>se(K),className:"p-1.5 rounded-lg text-slate-400 hover:text-emerald-300 hover:bg-emerald-950/40 transition-colors border border-transparent hover:border-emerald-500/30",title:"Edit endpoint parameters, models, or API key",children:m.jsx(t0,{className:"w-3.5 h-3.5"})}),!me&&i&&m.jsx("button",{type:"button",onClick:()=>{i(K.model_name,`custom:${K.id}`),e()},className:"px-2.5 py-1 rounded-lg bg-emerald-950 border border-emerald-500/40 text-emerald-300 hover:bg-emerald-900 text-[10px] font-semibold transition-colors",children:"Activate"}),m.jsx("button",{type:"button",onClick:()=>Ve(K.id,K.name),disabled:k===K.id,className:"p-1.5 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-950/40 transition-colors border border-transparent hover:border-rose-500/30",title:"Delete endpoint",children:k===K.id?m.jsx(tl,{className:"w-3.5 h-3.5 animate-spin"}):m.jsx(pv,{className:"w-3.5 h-3.5"})})]})]})},K.id)})})]})]}),m.jsxs("div",{className:"px-6 py-3 border-t border-slate-800 bg-slate-900/40 flex items-center justify-between text-[11px] text-slate-400 font-sans flex-shrink-0",children:[m.jsx("span",{children:"All saved models automatically populate in the Neural Engine menu."}),m.jsx("button",{type:"button",onClick:e,className:"px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-mono transition-colors",children:"Close"})]})]})});return wx.createPortal(Xe,document.body)},pf=({currentModel:t,availableModels:e,onSelectModel:n,onRefreshModels:i,compact:r=!1})=>{const[s,a]=j.useState(!1),[o,l]=j.useState(!1),[c,h]=j.useState(""),[f,u]=j.useState("all"),p=j.useRef(null);j.useEffect(()=>{const T=D=>{p.current&&!p.current.contains(D.target)&&a(!1)};return document.addEventListener("mousedown",T),()=>document.removeEventListener("mousedown",T)},[]);const g=e.find(T=>T.id&&T.id===t||T.name===t)||{name:t,provider:t.includes("/")&&!t.startsWith("openai/")?"openrouter":"ollama"},S=T=>{n(T.id||T.name,T.provider),a(!1)},v=e.filter(T=>{const D=T.name.toLowerCase().includes(c.toLowerCase())||T.description&&T.description.toLowerCase().includes(c.toLowerCase())||T.provider.toLowerCase().includes(c.toLowerCase()),V=f==="all"||(f==="custom"?T.provider.toLowerCase().startsWith("custom"):T.provider.toLowerCase()===f);return D&&V}),d=v.filter(T=>T.provider.toLowerCase().startsWith("custom")),x=v.filter(T=>T.provider.toLowerCase()==="openrouter"),y=v.filter(T=>T.provider.toLowerCase()==="ollama"),M=v.filter(T=>T.provider.toLowerCase()==="groq"),E=j.useMemo(()=>{const T={};for(const D of d){const V=D.custom_id||D.provider;if(!T[V]){let G=D.provider_name;if(!G){const k=D.name.match(/^(.+?)\s*\(/);G=k?k[1]:"Custom Endpoint"}T[V]={id:V,name:G,baseUrl:D.base_url,models:[]}}T[V].models.push(D)}return Object.values(T)},[d]),[b,C]=j.useState({}),_=T=>{if(c.trim().length>0)return!0;if(b[T]!==void 0)return b[T];const D=E.find(G=>G.id===T);return!D||D.models.some(G=>G.id&&G.id===t||G.name===t)?!0:E.length<=1},R=(T,D)=>{D.stopPropagation(),C(V=>{const G=_(T);return{...V,[T]:!G}})},L=T=>{const D=T.toLowerCase();if(D.startsWith("custom"))return"bg-emerald-950/80 border-emerald-500/40 text-emerald-300";switch(D){case"openrouter":return"bg-purple-950/80 border-purple-500/40 text-purple-300";case"groq":return"bg-amber-950/80 border-amber-500/40 text-amber-300";case"ollama":default:return"bg-cyan-950/80 border-cyan-500/40 text-cyan-300"}};return m.jsxs("div",{className:"relative font-mono select-none",ref:p,children:[m.jsxs("button",{type:"button",onClick:()=>a(!s),className:"flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-cyan-500/40 text-[11px] shadow-xl backdrop-blur-lg hover:border-cyan-400 hover:bg-slate-900/60 transition-all group",children:[m.jsx(Ah,{className:"w-3.5 h-3.5 text-cyan-400 group-hover:scale-110 transition-transform"}),m.jsx("span",{className:"font-semibold text-slate-100 max-w-[130px] truncate",children:g.name}),m.jsx("span",{className:`text-[9px] px-1.5 py-0.5 rounded border uppercase tracking-wider font-bold ${L(g.provider)}`,children:g.provider}),m.jsx($s,{className:`w-3 h-3 text-slate-400 transition-transform duration-200 ${s?"rotate-180 text-cyan-400":""}`})]}),s&&m.jsxs("div",{className:"absolute right-0 mt-2 w-80 sm:w-96 rounded-2xl bg-slate-950/95 border border-cyan-500/30 shadow-2xl backdrop-blur-2xl p-2.5 z-50 animate-in fade-in zoom-in-95 duration-150 text-xs",children:[m.jsxs("div",{className:"px-2 py-1 text-[10px] font-bold tracking-widest text-slate-400 uppercase border-b border-slate-800/80 mb-2 flex items-center justify-between",children:[m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsx(Xr,{className:"w-3 h-3 text-cyan-400"}),m.jsx("span",{children:"Select Neural Engine"})]}),m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsxs("button",{type:"button",onClick:T=>{T.stopPropagation(),l(!0),a(!1)},className:"px-2 py-0.5 rounded-lg border border-emerald-500/40 bg-emerald-950/70 hover:bg-emerald-900/90 text-emerald-300 text-[9px] font-bold flex items-center gap-1 transition-all shadow-sm hover:border-emerald-400",title:"Configure custom OpenAI-compatible endpoints",children:[m.jsx(to,{className:"w-2.5 h-2.5 text-emerald-400"}),m.jsx("span",{children:"+ CUSTOM"})]}),m.jsx("span",{className:"text-[9px] text-cyan-400/70 font-mono",children:e.length})]})]}),m.jsxs("div",{className:"relative mb-2",children:[m.jsx(jT,{className:"w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-500"}),m.jsx("input",{type:"text",value:c,onChange:T=>h(T.target.value),placeholder:"Search by name, provider...",className:"w-full bg-slate-900/90 border border-slate-800 rounded-xl pl-8 pr-2.5 py-1 text-[11px] text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50"})]}),m.jsxs("button",{type:"button",onClick:T=>{T.stopPropagation(),l(!0),a(!1)},className:"w-full mb-2 py-1.5 px-3 rounded-xl border border-emerald-500/40 bg-emerald-950/40 hover:bg-emerald-900/60 text-emerald-300 text-[11px] font-bold flex items-center justify-between transition-all shadow-md shadow-emerald-950/30 group",children:[m.jsxs("span",{className:"flex items-center gap-1.5",children:[m.jsx(Ji,{className:"w-3.5 h-3.5 text-emerald-400"}),m.jsx("span",{children:"Configure Custom Endpoints"})]}),m.jsxs("span",{className:"flex items-center gap-1 text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-200 border border-emerald-500/30 group-hover:bg-emerald-500/40",children:[m.jsx(to,{className:"w-2.5 h-2.5"}),m.jsx("span",{children:"Add / Manage"})]})]}),m.jsxs("div",{className:"flex items-center gap-1 mb-2 px-1 overflow-x-auto",children:[m.jsx("button",{onClick:()=>u("all"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${f==="all"?"bg-cyan-500/20 text-cyan-300 border border-cyan-500/40":"text-slate-400 hover:text-white"}`,children:"ALL"}),m.jsxs("button",{onClick:()=>u("custom"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="custom"?"bg-emerald-500/20 text-emerald-300 border border-emerald-500/40":"text-slate-400 hover:text-white"}`,children:[m.jsx(Ji,{className:"w-2.5 h-2.5 text-emerald-400"}),"CUSTOM"]}),m.jsxs("button",{onClick:()=>u("openrouter"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="openrouter"?"bg-purple-500/20 text-purple-300 border border-purple-500/40":"text-slate-400 hover:text-white"}`,children:[m.jsx(eo,{className:"w-2.5 h-2.5"}),"OPENROUTER"]}),m.jsxs("button",{onClick:()=>u("ollama"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="ollama"?"bg-cyan-500/20 text-cyan-300 border border-cyan-500/40":"text-slate-400 hover:text-white"}`,children:[m.jsx(Ji,{className:"w-2.5 h-2.5"}),"OLLAMA"]}),m.jsxs("button",{onClick:()=>u("groq"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${f==="groq"?"bg-amber-500/20 text-amber-300 border border-amber-500/40":"text-slate-400 hover:text-white"}`,children:[m.jsx(i0,{className:"w-2.5 h-2.5"}),"GROQ"]})]}),m.jsxs("div",{className:"max-h-72 overflow-y-auto space-y-2 pr-1 custom-scrollbar",children:[E.length>0&&m.jsxs("div",{children:[m.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-emerald-400 uppercase flex items-center justify-between",children:[m.jsxs("span",{className:"flex items-center gap-1",children:[m.jsx(Ji,{className:"w-3 h-3 text-emerald-400"}),m.jsx("span",{children:"Custom OpenAI Endpoints"})]}),m.jsxs("span",{className:"text-[8px] px-1 py-0.2 rounded bg-emerald-950/80 border border-emerald-500/40 text-emerald-300 font-mono",children:[d.length," ",d.length===1?"MODEL":"MODELS"]})]}),m.jsx("div",{className:"space-y-1.5 mt-1",children:E.map(T=>{const D=_(T.id),V=T.models.some(G=>G.id&&G.id===t||G.name===t);return m.jsxs("div",{className:"rounded-xl border border-emerald-500/25 bg-slate-900/40 overflow-hidden transition-all",children:[m.jsxs("div",{onClick:G=>R(T.id,G),className:`w-full px-2.5 py-1.5 flex items-center justify-between cursor-pointer transition-all select-none ${V?"bg-emerald-950/60 hover:bg-emerald-950/80 text-emerald-200":"hover:bg-slate-800/60 text-slate-300"}`,children:[m.jsxs("div",{className:"flex items-center gap-1.5 min-w-0 truncate",children:[m.jsx(NT,{className:`w-3.5 h-3.5 text-emerald-400 transition-transform duration-200 flex-shrink-0 ${D?"rotate-90":""}`}),m.jsx(Ji,{className:"w-3 h-3 text-emerald-400 flex-shrink-0"}),m.jsx("span",{className:"font-semibold text-[11px] truncate text-slate-200",children:T.name}),m.jsx("span",{className:"text-[9px] px-1.5 py-0.2 rounded-full bg-emerald-950/80 border border-emerald-500/30 text-emerald-300 font-mono flex-shrink-0",children:T.models.length})]}),m.jsx("div",{className:"flex items-center gap-1 flex-shrink-0",children:V&&m.jsx("span",{className:"text-[8px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-bold",children:"ACTIVE"})})]}),D&&m.jsx("div",{className:"p-1 space-y-0.5 bg-slate-950/60 border-t border-emerald-500/15 animate-in fade-in duration-150",children:T.models.map(G=>{const k=G.id&&G.id===t||G.name===t,Z=G.id||G.name;return m.jsxs("button",{onClick:()=>S(G),className:`w-full text-left pl-6 pr-2.5 py-1 rounded-lg flex items-center justify-between transition-all ${k?"bg-emerald-950/90 border border-emerald-500/60 text-emerald-200 shadow-sm shadow-emerald-950/40":"hover:bg-slate-900 text-slate-300 hover:text-white border border-transparent"}`,children:[m.jsxs("div",{className:"flex items-center gap-1.5 truncate",children:[m.jsx("span",{className:"text-emerald-400/50 text-[10px]",children:"•"}),m.jsx("span",{className:"font-mono text-[11px] truncate",children:Z}),G.is_primary&&m.jsx("span",{className:"text-[8px] px-1 rounded bg-emerald-950 border border-emerald-500/30 text-emerald-400",children:"default"})]}),k&&m.jsx(Qn,{className:"w-3 h-3 text-emerald-400 flex-shrink-0"})]},G.id||G.name)})})]},T.id)})})]}),x.length>0&&m.jsxs("div",{children:[m.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-purple-400 uppercase flex items-center justify-between",children:[m.jsxs("span",{className:"flex items-center gap-1",children:[m.jsx(eo,{className:"w-3 h-3 text-purple-400"}),m.jsx("span",{children:"OpenRouter Cloud (Free Models)"})]}),m.jsx("span",{className:"text-[8px] px-1 py-0.2 rounded bg-purple-950/80 border border-purple-500/40 text-purple-300 font-mono",children:"API LIVE"})]}),m.jsx("div",{className:"space-y-1 mt-0.5",children:x.map(T=>{const D=T.id&&T.id===t||T.name===t;return m.jsxs("button",{onClick:()=>S(T),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${D?"bg-purple-950/80 border border-purple-500/60 text-purple-200 shadow-md shadow-purple-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[m.jsxs("div",{className:"flex flex-col truncate pr-2",children:[m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsx("span",{className:"font-semibold truncate text-[11px]",children:T.name}),m.jsx("span",{className:"text-[8px] px-1 rounded bg-purple-900/60 text-purple-300 border border-purple-500/30",children:"OPENROUTER"})]}),T.description&&m.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:T.description})]}),D&&m.jsx(Qn,{className:"w-3.5 h-3.5 text-purple-400 flex-shrink-0"})]},T.id||T.name)})})]}),y.length>0&&m.jsxs("div",{className:"pt-1",children:[m.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-cyan-400 uppercase flex items-center justify-between",children:[m.jsxs("span",{className:"flex items-center gap-1",children:[m.jsx(Ji,{className:"w-3 h-3 text-cyan-400"}),m.jsx("span",{children:"Local Models (Ollama)"})]}),m.jsx("span",{className:"text-[8px] px-1 py-0.2 rounded bg-cyan-950/80 border border-cyan-500/40 text-cyan-300 font-mono",children:"OFFLINE"})]}),m.jsx("div",{className:"space-y-1 mt-0.5",children:y.map(T=>{const D=T.id&&T.id===t||T.name===t;return m.jsxs("button",{onClick:()=>S(T),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${D?"bg-cyan-950/80 border border-cyan-500/60 text-cyan-200 shadow-md shadow-cyan-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[m.jsxs("div",{className:"flex flex-col truncate pr-2",children:[m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsx("span",{className:"font-semibold truncate text-[11px]",children:T.name}),m.jsx("span",{className:"text-[8px] px-1 rounded bg-cyan-900/60 text-cyan-300 border border-cyan-500/30",children:"OLLAMA"})]}),T.description&&m.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:T.description})]}),D&&m.jsx(Qn,{className:"w-3.5 h-3.5 text-cyan-400 flex-shrink-0"})]},T.id||T.name)})})]}),M.length>0&&m.jsxs("div",{className:"pt-1",children:[m.jsxs("div",{className:"px-2.5 py-1 text-[9px] font-bold tracking-wider text-amber-400 uppercase flex items-center justify-between",children:[m.jsxs("span",{className:"flex items-center gap-1",children:[m.jsx(i0,{className:"w-3 h-3 text-amber-400"}),m.jsx("span",{children:"Cloud Ultra-Fast (Groq)"})]}),m.jsx("span",{className:"text-[8px] px-1 py-0.2 rounded bg-amber-950/80 border border-amber-500/40 text-amber-300 font-mono",children:"CLOUD"})]}),m.jsx("div",{className:"space-y-1 mt-0.5",children:M.map(T=>{const D=T.id&&T.id===t||T.name===t;return m.jsxs("button",{onClick:()=>S(T),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${D?"bg-amber-950/60 border border-amber-500/50 text-amber-200 shadow-md shadow-amber-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[m.jsxs("div",{className:"flex flex-col truncate pr-2",children:[m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsx("span",{className:"font-semibold truncate text-[11px]",children:T.name}),m.jsx("span",{className:"text-[8px] px-1 rounded bg-amber-900/60 text-amber-300 border border-amber-500/30",children:"GROQ"})]}),T.description&&m.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:T.description})]}),D&&m.jsx(Qn,{className:"w-3.5 h-3.5 text-amber-400 flex-shrink-0"})]},T.id||T.name)})})]}),v.length===0&&m.jsx("div",{className:"text-center py-6 text-slate-500 text-[11px]",children:"No models found matching your search."})]})]}),m.jsx(i2,{isOpen:o,onClose:()=>l(!1),onProviderSaved:i,onActivateProvider:(T,D)=>n(T,D),currentProvider:g.provider})]})},r2=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},mv=({currentVoice:t,onSelectVoice:e,defaultOpen:n=!1,placement:i="down",hideTrigger:r=!1,onClose:s})=>{const[a,o]=j.useState(n),[l,c]=j.useState([]),[h,f]=j.useState(()=>t||localStorage.getItem("friday_selected_voice")||"en-US-AriaNeural"),[u,p]=j.useState("all"),g=j.useRef(null);j.useEffect(()=>{t&&f(t)},[t]),j.useEffect(()=>{const x=r2();fetch(`${x}/api/tts/voices`).then(y=>y.json()).then(y=>{y.voices&&c(y.voices),y.current_voice&&(f(y.current_voice),localStorage.setItem("friday_selected_voice",y.current_voice))}).catch(()=>{})},[]),j.useEffect(()=>{const x=y=>{g.current&&!g.current.contains(y.target)&&(o(!1),s==null||s())};return document.addEventListener("mousedown",x),()=>document.removeEventListener("mousedown",x)},[s]);const S=async x=>{try{f(x),localStorage.setItem("friday_selected_voice",x),e&&e(x),await en("/api/tts/voice/switch",{voice_id:x}),o(!1),s==null||s()}catch(y){console.error("Error switching voice:",y)}},v=l.find(x=>x.id===h)||{name:h.replace("Neural","").replace("en-","").replace("US-","").replace("IN-",""),locale:"en"},d=l.filter(x=>u==="all"||x.category.toLowerCase().includes(u.toLowerCase()));return m.jsxs("div",{className:"relative font-mono select-none",ref:g,children:[!r&&m.jsxs("button",{type:"button",onClick:()=>o(!a),className:"flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-emerald-500/40 text-[11px] shadow-xl backdrop-blur-lg hover:border-emerald-400 hover:bg-slate-900/60 transition-all group",children:[m.jsx(Ch,{className:"w-3.5 h-3.5 text-emerald-400 group-hover:scale-110 transition-transform"}),m.jsx("span",{className:"font-semibold text-slate-100 max-w-[120px] truncate",children:v.name}),m.jsx("span",{className:"text-[9px] px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-950/80 text-emerald-300 uppercase tracking-wider font-bold",children:v.locale||"TTS"}),m.jsx($s,{className:`w-3 h-3 text-slate-400 transition-transform duration-200 ${a?"rotate-180 text-emerald-400":""}`})]}),a&&m.jsxs("div",{className:`absolute right-0 ${i==="up"?"bottom-full mb-2":"mt-2"} w-80 rounded-2xl bg-slate-950/95 border border-emerald-500/30 shadow-2xl backdrop-blur-2xl p-2.5 z-50 animate-in fade-in zoom-in-95 duration-150 text-xs`,children:[m.jsxs("div",{className:"px-2 py-1 text-[10px] font-bold tracking-widest text-slate-400 uppercase border-b border-slate-800/80 mb-2 flex items-center justify-between",children:[m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsx(Xr,{className:"w-3 h-3 text-emerald-400"}),m.jsx("span",{children:"Select Voice Persona"})]}),m.jsxs("span",{className:"text-[9px] text-emerald-400/70 font-mono",children:[l.length," voices"]})]}),m.jsxs("div",{className:"flex items-center gap-1 mb-2 px-1",children:[m.jsx("button",{onClick:()=>p("all"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${u==="all"?"bg-emerald-500/20 text-emerald-300 border border-emerald-500/40":"text-slate-400 hover:text-white"}`,children:"ALL"}),m.jsx("button",{onClick:()=>p("indian"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${u==="indian"?"bg-orange-500/20 text-orange-300 border border-orange-500/40":"text-slate-400 hover:text-white"}`,children:"INDIAN (EN-IN)"}),m.jsx("button",{onClick:()=>p("us"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${u==="us"?"bg-cyan-500/20 text-cyan-300 border border-cyan-500/40":"text-slate-400 hover:text-white"}`,children:"US"}),m.jsx("button",{onClick:()=>p("british"),className:`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${u==="british"?"bg-purple-500/20 text-purple-300 border border-purple-500/40":"text-slate-400 hover:text-white"}`,children:"UK"})]}),m.jsx("div",{className:"max-h-60 overflow-y-auto space-y-1 pr-1 custom-scrollbar",children:d.map(x=>{const y=x.id===h,M=x.locale==="en-IN";return m.jsxs("button",{onClick:()=>S(x.id),className:`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${y?"bg-emerald-950/80 border border-emerald-500/60 text-emerald-200 shadow-md shadow-emerald-950/50":"hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent"}`,children:[m.jsxs("div",{className:"flex flex-col truncate pr-2",children:[m.jsxs("div",{className:"flex items-center gap-1.5",children:[m.jsx("span",{className:"font-semibold truncate text-[11px]",children:x.name}),m.jsxs("span",{className:`text-[8px] px-1 rounded border ${M?"bg-orange-950/80 border-orange-500/40 text-orange-300":"bg-slate-900 border-slate-700 text-slate-400"}`,children:[x.locale," • ",x.gender]})]}),x.description&&m.jsx("span",{className:"text-[10px] text-slate-400 truncate",children:x.description})]}),y&&m.jsx(Qn,{className:"w-3.5 h-3.5 text-emerald-400 flex-shrink-0"})]},x.id)})})]})]})},s2=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},a2=({isOpen:t,onClose:e,messages:n,onSendMessage:i,isListening:r,onToggleMic:s,currentModel:a="openai/gpt-oss-120b",onModelChange:o,currentVoice:l,onVoiceChange:c,availableModels:h})=>{const[f,u]=j.useState(""),[p,g]=j.useState([]),[S,v]=j.useState(null),d=j.useRef(null),x=h&&h.length>0?h:p;j.useEffect(()=>{if(h&&h.length>0)return;const E=s2();fetch(`${E}/api/models`).then(b=>b.json()).then(b=>{b.available_models&&g(b.available_models)}).catch(()=>{})},[h]),j.useEffect(()=>{var E;(E=d.current)==null||E.scrollIntoView({behavior:"smooth"})},[n]);const y=E=>{E.preventDefault(),f.trim()&&(i(f),u(""))},M=(E,b)=>{navigator.clipboard.writeText(b),v(E),setTimeout(()=>v(null),2e3)};return t?m.jsxs("div",{className:"fixed inset-y-4 right-4 w-[430px] max-w-[95vw] glass-panel-glow rounded-3xl flex flex-col z-50 border border-cyan-500/30 overflow-hidden shadow-2xl animate-in slide-in-from-right duration-300",children:[m.jsxs("div",{className:"flex flex-col border-b border-cyan-500/20 bg-slate-950/80 p-4 gap-2.5",children:[m.jsxs("div",{className:"flex items-center justify-between",children:[m.jsxs("div",{className:"flex items-center space-x-2.5",children:[m.jsx("div",{className:"w-7 h-7 rounded-lg bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center",children:m.jsx(n0,{className:"w-4 h-4 text-cyan-400"})}),m.jsxs("div",{children:[m.jsxs("div",{className:"text-xs font-bold font-mono tracking-wider text-slate-100 flex items-center gap-1.5",children:["FRIDAY TELEMETRY",m.jsx("span",{className:"w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping"})]}),m.jsx("div",{className:"text-[10px] font-mono text-cyan-400/80",children:"Neural Workspace v2.0"})]})]}),m.jsx("button",{onClick:e,className:"p-1.5 rounded-xl hover:bg-slate-800/80 text-slate-400 hover:text-white transition-colors",children:m.jsx(ni,{className:"w-4 h-4"})})]}),m.jsxs("div",{className:"flex items-center justify-between pt-1 border-t border-slate-800/60",children:[m.jsxs("span",{className:"text-[11px] font-mono text-slate-400 flex items-center gap-1",children:[m.jsx(Xr,{className:"w-3 h-3 text-cyan-400"})," Model:"]}),m.jsx(pf,{currentModel:a,availableModels:x,onSelectModel:(E,b)=>o&&o(E,b)})]}),m.jsxs("div",{className:"flex items-center justify-between pt-1 border-t border-slate-800/60",children:[m.jsxs("span",{className:"text-[11px] font-mono text-slate-400 flex items-center gap-1",children:[m.jsx(Ch,{className:"w-3 h-3 text-emerald-400"})," Voice:"]}),m.jsx(mv,{currentVoice:l,onSelectVoice:c})]})]}),m.jsxs("div",{className:"flex-1 overflow-y-auto p-4 space-y-3 font-mono text-xs hologram-grid",children:[n.length===0?m.jsxs("div",{className:"text-center text-slate-500 py-16 flex flex-col items-center gap-2",children:[m.jsx(n0,{className:"w-8 h-8 text-slate-600 mb-1"}),m.jsx("span",{className:"text-xs",children:"No telemetry recorded yet."}),m.jsx("span",{className:"text-[11px] text-cyan-400/90 font-bold",children:'Say "Friday" or enter a query.'})]}):n.map(E=>m.jsxs("div",{className:`p-3.5 rounded-2xl transition-all relative group ${E.role==="user"?"bg-cyan-950/40 border border-cyan-500/30 text-cyan-100 ml-6 shadow-lg shadow-cyan-950/30":E.role==="tool"?"bg-purple-950/30 border border-purple-500/30 text-purple-200 shadow-md":"bg-slate-900/80 border border-slate-800/90 text-slate-200 mr-4 shadow-xl"}`,children:[m.jsxs("div",{className:"flex items-center justify-between text-[10px] text-slate-400 mb-1.5",children:[m.jsxs("span",{className:`uppercase font-bold tracking-wider flex items-center gap-1.5 ${E.role==="user"?"text-cyan-400":E.role==="tool"?"text-purple-400":"text-emerald-400"}`,children:[E.role==="tool"&&m.jsx(ZT,{className:"w-3 h-3 text-purple-400"}),E.role==="assistant"&&m.jsx(Xr,{className:"w-3 h-3 text-emerald-400"}),E.toolName||E.role]}),m.jsxs("div",{className:"flex items-center gap-2",children:[m.jsx("span",{children:E.timestamp}),m.jsx("button",{onClick:()=>M(E.id,E.text),className:"opacity-0 group-hover:opacity-100 transition-opacity p-0.5 hover:text-white",title:"Copy text",children:S===E.id?m.jsx(Qn,{className:"w-3 h-3 text-emerald-400"}):m.jsx(IT,{className:"w-3 h-3"})})]})]}),m.jsx("p",{className:"whitespace-pre-wrap leading-relaxed select-text font-sans text-xs",children:E.text})]},E.id)),m.jsx("div",{ref:d})]}),m.jsxs("form",{onSubmit:y,className:"p-3.5 border-t border-slate-800/80 bg-slate-950/90 flex items-center gap-2",children:[m.jsx("button",{type:"button",onClick:s,className:`p-2.5 rounded-xl border transition-all ${r?"bg-rose-500/20 border-rose-500 text-rose-400 animate-pulse":"bg-slate-900 border-slate-800 text-slate-400 hover:text-white hover:border-slate-700"}`,children:m.jsx(Zl,{className:"w-4 h-4"})}),m.jsx("input",{type:"text",value:f,onChange:E=>u(E.target.value),placeholder:"Command Friday or type prompt...",className:"flex-1 bg-slate-900/90 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50 focus:ring-1 focus:ring-cyan-500/20 font-sans"}),m.jsx("button",{type:"submit",className:"p-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 text-white hover:from-cyan-500 hover:to-blue-500 transition-all shadow-lg shadow-cyan-500/25 hover:scale-105 active:scale-95",children:m.jsx(fv,{className:"w-4 h-4"})})]})]}):null},o2=({onAction:t})=>{const e=[{id:"screenshot",label:"Vision",title:"Screen Vision",icon:cv,color:"hover:text-cyan-300 hover:border-cyan-500/40 hover:shadow-cyan-500/20"},{id:"weather",label:"Weather",title:"Local Weather",icon:DT,color:"hover:text-amber-300 hover:border-amber-500/40 hover:shadow-amber-500/20"},{id:"crawl",label:"Tech Radar",title:"HN Tech Radar",icon:eo,color:"hover:text-blue-300 hover:border-blue-500/40 hover:shadow-blue-500/20"},{id:"health",label:"Diagnostics",title:"System Diagnostics",icon:Eh,color:"hover:text-emerald-300 hover:border-emerald-500/40 hover:shadow-emerald-500/20"},{id:"downloads",label:"Downloads",title:"Downloads Folder",icon:FT,color:"hover:text-purple-300 hover:border-purple-500/40 hover:shadow-purple-500/20"},{id:"timer",label:"Timer",title:"1-Min Timer",icon:ff,color:"hover:text-yellow-300 hover:border-yellow-500/40 hover:shadow-yellow-500/20"},{id:"lock",label:"Lock",title:"Lock Workstation",icon:zT,color:"hover:text-rose-300 hover:border-rose-500/40 hover:shadow-rose-500/20"}];return m.jsx("div",{className:"flex items-center justify-center gap-1.5 p-1.5 rounded-2xl glass-panel border border-cyan-500/20 shadow-2xl backdrop-blur-xl max-w-full overflow-x-auto",children:e.map(n=>{const i=n.icon;return m.jsxs("button",{onClick:()=>t(n.id),title:n.title,className:`flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-950/70 border border-slate-800/80 text-slate-300 text-[11px] font-mono whitespace-nowrap shrink-0 transition-all duration-200 hover:scale-105 hover:bg-slate-900/90 shadow-md ${n.color}`,children:[m.jsx(i,{className:"w-3.5 h-3.5 shrink-0"}),m.jsx("span",{className:"whitespace-nowrap font-medium",children:n.label})]},n.id)})})},r0=({pending:t,onConfirm:e,onCancel:n})=>t?m.jsx("div",{className:"fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm",role:"dialog","aria-modal":"true","aria-labelledby":"confirm-title",children:m.jsxs("div",{className:"w-full max-w-md mx-4 rounded-2xl border border-amber-500/40 bg-slate-900/95 shadow-2xl p-6",children:[m.jsxs("div",{className:"flex items-start gap-3",children:[m.jsx("div",{className:"p-2 rounded-full bg-amber-500/15 border border-amber-500/40",children:m.jsx(YT,{className:"w-5 h-5 text-amber-400"})}),m.jsxs("div",{className:"flex-1",children:[m.jsx("h2",{id:"confirm-title",className:"text-sm font-bold text-amber-200 tracking-wide",children:"Confirm action"}),m.jsx("p",{className:"mt-2 text-xs text-slate-300 leading-relaxed",children:t.prompt}),m.jsxs("p",{className:"mt-2 text-[11px] font-mono text-slate-500 break-words",children:[t.tool,t.arguments&&Object.keys(t.arguments).length>0?`(${JSON.stringify(t.arguments)})`:"()"]})]})]}),m.jsxs("div",{className:"mt-5 flex items-center justify-end gap-2",children:[m.jsxs("button",{onClick:n,className:"flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-700 text-xs font-mono text-slate-300 hover:bg-slate-800 transition-all",children:[m.jsx(ni,{className:"w-3.5 h-3.5"}),"Cancel"]}),m.jsxs("button",{onClick:e,autoFocus:!0,className:"flex items-center gap-1.5 px-4 py-2 rounded-lg bg-amber-500/90 hover:bg-amber-400 text-slate-950 text-xs font-bold transition-all",children:[m.jsx(Qn,{className:"w-3.5 h-3.5"}),"Confirm"]})]})]})}):null,s0=({message:t,onDismiss:e,autoHideMs:n=6e3})=>(j.useEffect(()=>{if(!t)return;const i=setTimeout(e,n);return()=>clearTimeout(i)},[t,n,e]),t?m.jsx("div",{className:"fixed bottom-4 right-4 z-50 max-w-sm",role:"alert",children:m.jsxs("div",{className:"flex items-start gap-2.5 rounded-xl border border-rose-500/50 bg-rose-950/90 px-4 py-3 shadow-2xl backdrop-blur-md",children:[m.jsx(bh,{className:"w-4 h-4 text-rose-400 mt-0.5 flex-shrink-0"}),m.jsx("span",{className:"flex-1 text-xs text-rose-100 leading-relaxed",children:t}),m.jsx("button",{onClick:e,className:"text-rose-300 hover:text-white transition-colors","aria-label":"Dismiss error",children:m.jsx(ni,{className:"w-3.5 h-3.5"})})]})}):null),a0=({onAutopilotClick:t})=>{var s,a;const[e,n]=j.useState(null);if(j.useEffect(()=>{const o=l=>{l.detail&&l.detail.instruction&&n(l.detail)};return window.addEventListener("friday_guide_target",o),()=>{window.removeEventListener("friday_guide_target",o)}},[]),!e)return null;const i=e.rect||((s=e.target)==null?void 0:s.rect),r=((a=e.target)==null?void 0:a.name)||"Selected Element";return m.jsxs("div",{className:"fixed inset-0 pointer-events-none z-50 overflow-hidden animate-fade-in font-sans",children:[i&&i.w>0&&i.h>0&&m.jsxs("div",{className:"absolute border-2 border-cyan-400 rounded-lg pointer-events-auto shadow-[0_0_25px_rgba(6,182,212,0.6)] animate-pulse",style:{left:`${i.x}px`,top:`${i.y}px`,width:`${i.w}px`,height:`${i.h}px`,transition:"all 0.25s ease-out"},children:[m.jsx("div",{className:"absolute -top-1 -left-1 w-2.5 h-2.5 border-t-2 border-l-2 border-cyan-300"}),m.jsx("div",{className:"absolute -top-1 -right-1 w-2.5 h-2.5 border-t-2 border-r-2 border-cyan-300"}),m.jsx("div",{className:"absolute -bottom-1 -left-1 w-2.5 h-2.5 border-b-2 border-l-2 border-cyan-300"}),m.jsx("div",{className:"absolute -bottom-1 -right-1 w-2.5 h-2.5 border-b-2 border-r-2 border-cyan-300"}),m.jsxs("div",{className:"absolute -top-7 left-0 transform -translate-y-full bg-slate-950/90 text-cyan-300 border border-cyan-500/50 px-2 py-0.5 rounded text-[10px] font-mono whitespace-nowrap shadow-md backdrop-blur-md flex items-center gap-1",children:[m.jsx(qT,{className:"w-3 h-3 text-cyan-400 animate-spin"}),m.jsx("span",{children:r})]})]}),m.jsxs("div",{className:"absolute top-6 left-1/2 transform -translate-x-1/2 pointer-events-auto bg-slate-900/95 border border-cyan-500/40 rounded-2xl p-4 shadow-2xl backdrop-blur-xl max-w-md w-full animate-slide-down flex flex-col gap-2.5",children:[m.jsxs("div",{className:"flex items-center justify-between border-b border-cyan-500/20 pb-2",children:[m.jsxs("div",{className:"flex items-center gap-2 text-cyan-400 font-mono text-xs font-semibold",children:[m.jsx(Xr,{className:"w-3.5 h-3.5"}),m.jsx("span",{children:"FRIDAY VISUAL CO-PILOT"})]}),m.jsx("button",{onClick:()=>n(null),className:"text-slate-400 hover:text-slate-200 transition-colors",title:"Dismiss guide",children:m.jsx(ni,{className:"w-3.5 h-3.5"})})]}),m.jsx("p",{className:"text-sm font-medium text-slate-100 leading-snug",children:e.instruction}),e.note&&m.jsx("p",{className:"text-[11px] font-mono text-cyan-300/80",children:e.note}),m.jsxs("div",{className:"flex items-center justify-end gap-2 pt-1",children:[t&&r&&m.jsxs("button",{onClick:()=>{t(r),n(null)},className:"flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-mono text-xs font-bold transition-all shadow-md active:scale-95",children:[m.jsx(GT,{className:"w-3 h-3"}),m.jsx("span",{children:"Do it for me (Autopilot)"})]}),m.jsxs("button",{onClick:()=>n(null),className:"flex items-center gap-1 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-mono text-xs transition-all",children:[m.jsx(Qn,{className:"w-3 h-3 text-emerald-400"}),m.jsx("span",{children:"Got it"})]})]})]})]})},o0=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t};function l2(){const[t,e]=j.useState(()=>localStorage.getItem("friday_selected_model")||"friday:latest"),[n,i]=j.useState(()=>localStorage.getItem("friday_selected_voice")||"en-US-AriaNeural"),[r,s]=j.useState([]),[a,o]=j.useState([]),l=j.useCallback(async()=>{var u,p;const f=o0();try{const S=await(await fetch(`${f}/api/models`)).json();S.available_models&&s(S.available_models),(u=S.current)!=null&&u.model&&(e(S.current.model),localStorage.setItem("friday_selected_model",S.current.model)),(p=S.current)!=null&&p.provider&&localStorage.setItem("friday_selected_provider",S.current.provider)}catch(g){console.error("Failed to refresh models:",g)}},[]);j.useEffect(()=>{let f=!0;const u=o0();return fetch(`${u}/api/models`).then(p=>p.json()).then(p=>{var g,S;f&&(p.available_models&&s(p.available_models),(g=p.current)!=null&&g.model&&(e(p.current.model),localStorage.setItem("friday_selected_model",p.current.model)),(S=p.current)!=null&&S.provider&&localStorage.setItem("friday_selected_provider",p.current.provider))}).catch(()=>{}),fetch(`${u}/api/tts/voices`).then(p=>p.json()).then(p=>{f&&(p.voices&&o(p.voices),p.current_voice&&(i(p.current_voice),localStorage.setItem("friday_selected_voice",p.current_voice)))}).catch(()=>{}),()=>{f=!1}},[]);const c=j.useCallback(async(f,u)=>{e(f),localStorage.setItem("friday_selected_model",f),localStorage.setItem("friday_selected_provider",u);try{await en("/api/settings",{model:f,provider:u}),await l()}catch(p){console.error("Failed to persist model switch:",p)}},[l]),h=j.useCallback(async f=>{i(f),localStorage.setItem("friday_selected_voice",f);try{await en("/api/tts/voice/switch",{voice:f})}catch(u){console.error("Failed to persist voice switch:",u)}},[]);return{currentModel:t,currentVoice:n,availableModels:r,availableVoices:a,setCurrentModel:e,setCurrentVoice:i,selectModel:c,selectVoice:h,refreshModels:l}}function c2({isVoiceActive:t=!1,onModelSwitched:e,onVoiceSwitched:n,onTtsStarted:i,onTtsChunkStarted:r,onTtsFinished:s,onTtsCancelled:a,onWakeDetected:o}={}){const[l,c]=j.useState("idle"),[h,f]=j.useState([]),[u,p]=j.useState(!1),g=j.useRef(null),S=j.useRef(!1),v=j.useRef(""),d=j.useRef(null),x=j.useRef(e),y=j.useRef(n),M=j.useRef(t),E=j.useRef(i),b=j.useRef(r),C=j.useRef(s),_=j.useRef(a),R=j.useRef(o);return j.useEffect(()=>{x.current=e,y.current=n,M.current=t,E.current=i,b.current=r,C.current=s,_.current=a,R.current=o},[e,n,t,i,r,s,a,o]),j.useEffect(()=>{let L=null,T=!0;const D=async(V=!1)=>{if(T)try{const G=await t2(V);if(!T)return;const k=new WebSocket(G);g.current=k,k.onopen=()=>{T&&(p(!0),console.log("[HUD WS] Connected to FRIDAY backend"))},k.onmessage=Z=>{var B,U,q,ne,ce,ue,Le,Ye,Be,Q,se,ae,fe,Ae,ge,qe,Ve,Xe,K,me;if(T)try{const he=JSON.parse(Z.data),je=new Date().toLocaleTimeString(),Ee=he.type||he.event;if(Ee==="tts_start"||Ee==="tts_started"){S.current=!0,clearTimeout(d.current),c("speaking");const Ce=((B=he.data)==null?void 0:B.data)||he.data||{},ze=Ce.text||"";ze&&(v.current=ze.toLowerCase().trim()),(U=E.current)==null||U.call(E,Ce.session_id||"",ze)}else if(Ee==="tts_chunk_started"){S.current=!0,c("speaking");const Ce=((q=he.data)==null?void 0:q.data)||he.data||{},ze=(Ce.text||"").toLowerCase().trim();ze&&(v.current=v.current?`${v.current} ${ze}`:ze),(ne=b.current)==null||ne.call(b,Ce.session_id||"",ze)}else if(Ee==="tts_end"||Ee==="tts_finished"||Ee==="tts_cancelled"||Ee==="voice.barge_in"){clearTimeout(d.current),S.current=!1;const Ce=((ce=he.data)==null?void 0:ce.data)||he.data||{},ze=Ce.session_id||Ce.previous_tts_session_id||"";Ee==="tts_cancelled"||Ee==="voice.barge_in"||Ee==="tts_end"&&!!Ce.interrupted?_.current?_.current(ze):c(M.current?"listening":"idle"):C.current?C.current(ze):c(M.current?"listening":"idle")}else if(Ee==="agent_processing")c("thinking");else if(Ee==="model_switched")(ue=he.data)!=null&&ue.model&&x.current&&x.current(he.data.model,he.data.provider||"");else if(Ee==="voice_switched")(Le=he.data)!=null&&Le.voice_id&&y.current&&y.current(he.data.voice_id);else if(Ee==="tool_call"){c("thinking");const Ce=((Ye=he.data)==null?void 0:Ye.name)||((Be=he.data)==null?void 0:Be.tool)||"tool",ze=((Q=he.data)==null?void 0:Q.arguments)||{};f(it=>[...it,{id:`tool-${Date.now()}`,role:"tool",toolName:Ce,text:`Tool: ${Ce}(${JSON.stringify(ze)})`,timestamp:je}])}else if(Ee==="tool_result"){const Ce=((se=he.data)==null?void 0:se.name)||((ae=he.data)==null?void 0:ae.tool)||"tool",ze=((fe=he.data)==null?void 0:fe.result)!==void 0?he.data.result:he.data;f(it=>[...it,{id:`res-${Date.now()}`,role:"tool",toolName:Ce,text:`Result: ${JSON.stringify(ze).slice(0,250)}`,timestamp:je}])}else if(Ee==="task_progress")c("thinking");else if(Ee==="task_failed"){const Ce=((Ae=he.data)==null?void 0:Ae.error)||"Task execution failed",ze=((ge=he.data)==null?void 0:ge.failure_type)||"UNKNOWN";f(it=>[...it,{id:`fail-${Date.now()}`,role:"assistant",text:`[Error: ${ze}] ${Ce}`,timestamp:je}])}else if(Ee==="agent_response"||Ee==="response"||Ee==="agent_completed"){const Ce=((qe=he.data)==null?void 0:qe.text)||((Ve=he.data)==null?void 0:Ve.response)||"";Ce&&(v.current=Ce.toLowerCase().trim(),f(ze=>ze.length>0&&ze[ze.length-1].role==="assistant"&&ze[ze.length-1].text===Ce?ze:[...ze,{id:`resp-${Date.now()}`,role:"assistant",text:Ce,timestamp:je}]))}else Ee==="wake_detected"?(c("listening"),(Xe=R.current)==null||Xe.call(R)):Ee==="timer_created"||Ee==="timer_cancelled"||Ee==="timer_expired"||Ee==="reminder_alert"?window.dispatchEvent(new CustomEvent("friday_timer_event",{detail:{type:Ee,data:he.data||he}})):Ee==="guide_target"?window.dispatchEvent(new CustomEvent("friday_guide_target",{detail:he.data||he})):Ee==="screen_overlay"?(me=(K=window.electronAPI)==null?void 0:K.sendOverlayCommand)==null||me.call(K,he.data||he):Ee==="clipboard_suggestion"?window.dispatchEvent(new CustomEvent("friday_clipboard_suggestion",{detail:he.data||he})):Ee==="voice_mode"&&window.dispatchEvent(new CustomEvent("friday_voice_mode",{detail:he.data||he}))}catch(he){console.error("[HUD WS] Error processing message:",he)}},k.onclose=()=>{T&&(p(!1),clearTimeout(L),L=setTimeout(()=>D(!0),3e3))},k.onerror=()=>{T&&p(!1)}}catch{if(!T)return;p(!1),clearTimeout(L),L=setTimeout(D,3e3)}};return D(),()=>{T=!1,clearTimeout(L),clearTimeout(d.current),g.current&&(g.current.onclose=null,g.current.onerror=null,g.current.onmessage=null,g.current.onopen=null,g.current.close(),g.current=null)}},[]),{state:l,setState:c,messages:h,setMessages:f,isWsConnected:u,isSpeakingRef:S,lastSpokenTextRef:v,ttsCooldownTimerRef:d}}const u2=new Set(["a","an","the","and","or","in","on","at","to","for","of","is","it","my","your","i"]),l0=new Set(["open","play","stop","cancel","pause","resume","mute","unmute","close","what","how","who","time","send","message","proceed","confirm","launch","search","check","tell","read","decrease","increase","lower","raise","scroll","move","minimize","maximize","snap","yes","no"]),d2=/^(?:(?:yes|yeah|yep|yup|no|nope)(?:\s+(?:yes|yeah|yep|yup|no|nope|please))?|confirm|proceed|do it|go ahead|cancel|abort|never\s*mind|ok|okay|ok yes|yes please)$/;function ma(t){return t.includes("say yes to confirm")||t.includes("are you sure you want me to proceed")||t.includes("to confirm or no to cancel")}class f2{constructor(){vt(this,"spokenHistory",[]);vt(this,"activeTtsChunk","");vt(this,"lastTtsEndTime",0)}setActiveTtsChunk(e){this.activeTtsChunk=(e||"").toLowerCase().trim()}notifyTtsFinished(){this.lastTtsEndTime=Date.now(),this.activeTtsChunk=""}registerSpokenText(e){if(!e||!e.trim())return;const n=e.trim(),i=this.normalize(n);if(!i)return;const r=Date.now(),s=this.getMeaningfulTokens(i),a=new Set(s),o=this.extractBigrams(s);this.spokenHistory.push({text:i,tokens:s,tokenSet:a,bigrams:o,timestamp:r});const l=n.split(/[.!?:\n]+/).map(c=>c.trim()).filter(c=>c.length>5);for(const c of l){const h=this.normalize(c);if(h.length>5){const f=this.getMeaningfulTokens(h);this.spokenHistory.push({text:h,tokens:f,tokenSet:new Set(f),bigrams:this.extractBigrams(f),timestamp:r})}}this.purgeExpired(r)}evaluate(e,n=!1){if(!e||!e.trim())return{isEcho:!1,reason:"empty",confidence:0};let i=this.normalize(e);if(!i)return{isEcho:!1,reason:"normalized_empty",confidence:0};const r=["friday","hey friday","hi friday","ok friday","okay friday"];for(const u of r)if(i.startsWith(u)){const p=i.slice(u.length).trim();if(p.length>3)i=p;else return{isEcho:!1,reason:"wake_prefix",confidence:0}}if(d2.test(i))return{isEcho:!1,reason:"explicit_confirmation_reply",confidence:0};const s=Date.now();this.purgeExpired(s);const a=s-this.lastTtsEndTime<2500;if(!n&&!a)return{isEcho:!1,reason:"speaker_silent",confidence:0};const o=this.getMeaningfulTokens(i);if(o.length===0)return{isEcho:!1,reason:"no_tokens",confidence:0};const l=Array.from(new Set(o)),c=ma(i)||i.includes("are you sure you want"),h=l.length<=3;if(h&&l.some(u=>l0.has(u))){if(n&&this.activeTtsChunk){const u=this.normalize(this.activeTtsChunk);if(u&&i.length>=12&&!(ma(u)&&!c)&&u.includes(i))return{isEcho:!0,reason:"exact_short_substring",confidence:.95}}for(const u of this.spokenHistory)if(s-u.timestamp<4e3&&i.length>=12&&!(ma(u.text)&&!c)&&u.text.includes(i))return{isEcho:!0,reason:"exact_short_substring",confidence:.95};return{isEcho:!1,reason:"short_command_shield",confidence:0}}new Set(l);const f=this.extractBigrams(o);if(n&&this.activeTtsChunk){const u=this.normalize(this.activeTtsChunk);if(u&&i.length>=6&&!(ma(u)&&!c)&&u.includes(i))return{isEcho:!0,reason:"active_tts_chunk_match",confidence:.98}}for(const u of this.spokenHistory){if(ma(u.text)&&!c)continue;if(i.length>=8&&u.text.includes(i))return{isEcho:!0,reason:"history_substring",confidence:.9};if(f.size>0&&u.bigrams.size>0){let x=0;for(const y of f)u.bigrams.has(y)&&x++;if(x>=2||f.size===1&&x===1&&!h)return{isEcho:!0,reason:"bigram_overlap",confidence:.85}}let p=0;for(const x of l)if(u.tokenSet.has(x))p++;else for(const y of u.tokenSet)if(this.stemsMatch(x,y)){p++;break}const g=p/l.length,S=l.some(x=>l0.has(x)),v=h||!S?2:3,d=h?.5:S?.38:.48;if(p>=v&&g>=d)return{isEcho:!0,reason:"token_overlap",confidence:g}}return{isEcho:!1,reason:"no_match",confidence:0}}normalize(e){return(e||"").toLowerCase().replace(/[^a-z0-9\s]/g," ").replace(/\s+/g," ").trim()}getMeaningfulTokens(e){return e.split(" ").filter(n=>n.length>1&&!u2.has(n))}extractBigrams(e){const n=new Set;if(e.length<2)return n;for(let i=0;i<e.length-1;i++)n.add(`${e[i]} ${e[i+1]}`);return n}stemsMatch(e,n){if(e===n)return!0;const i=Math.min(e.length,n.length);if(i>=4&&e.slice(0,4)===n.slice(0,4)){let r=0;for(let s=0;s<i&&e[s]===n[s];s++)r++;return r>=4&&Math.abs(e.length-n.length)<=3}return!1}purgeExpired(e){this.spokenHistory=this.spokenHistory.filter(n=>e-n.timestamp<45e3)}}const Sn=new f2,h2=`
class PcmProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    const targetRate = (options && options.processorOptions && options.processorOptions.targetRate) || 16000;
    this.ratio = sampleRate / targetRate;
    this.acc = 0;
    this.carry = [];
    // Accumulate 30ms frames (480 samples at 16kHz) so onset/silence math matches speech syllabic timing
    this.frameTarget = 480;
    this.outBuf = new Int16Array(this.frameTarget);
    this.outPos = 0;
    this.sumSq = 0;
  }
  _pushSample(s) {
    const clamped = s < -1 ? -1 : (s > 1 ? 1 : s);
    this.outBuf[this.outPos++] = clamped < 0 ? clamped * 0x8000 : clamped * 0x7fff;
    this.sumSq += clamped * clamped;
    if (this.outPos >= this.frameTarget) {
      const chunk = this.outBuf;
      const rms = Math.sqrt(this.sumSq / this.frameTarget);
      this.port.postMessage({ buffer: chunk.buffer, level: rms }, [chunk.buffer]);
      this.outBuf = new Int16Array(this.frameTarget);
      this.outPos = 0;
      this.sumSq = 0;
    }
  }
  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    if (!ch || !ch.length) return true;

    const input = this.carry.length ? Float32Array.from([...this.carry, ...ch]) : ch;

    if (this.ratio <= 1.001) {
      for (let i = 0; i < input.length; i++) {
        this._pushSample(input[i]);
      }
      this.carry = [];
      return true;
    }

    const outLen = Math.floor((input.length - this.acc) / this.ratio);
    if (outLen <= 0) { this.carry = Array.from(input); return true; }
    let pos = this.acc;
    for (let i = 0; i < outLen; i++) {
      const start = Math.floor(pos);
      const end = Math.min(input.length, Math.floor(pos + this.ratio));
      let sum = 0;
      for (let j = start; j < end; j++) sum += input[j];
      this._pushSample(sum / Math.max(1, end - start));
      pos += this.ratio;
    }
    const consumed = Math.floor(pos);
    this.acc = pos - consumed;
    this.carry = consumed < input.length ? Array.from(input.subarray(consumed)) : [];
    return true;
  }
}
registerProcessor('pcm-processor', PcmProcessor);
`;async function p2(t,e){const n=window.AudioContext||window.webkitAudioContext,i=new n;i.state==="suspended"&&await i.resume();const r=i.createMediaStreamSource(t);let s=null,a=null,o=null;try{const c=new Blob([h2],{type:"application/javascript"});o=URL.createObjectURL(c),await i.audioWorklet.addModule(o),s=new AudioWorkletNode(i,"pcm-processor",{processorOptions:{targetRate:16e3}}),s.port.onmessage=f=>{if(f.data&&f.data.buffer){const u=new Uint8Array(f.data.buffer);e(u,f.data.level||0)}};const h=i.createGain();h.gain.value=0,r.connect(s),s.connect(h),h.connect(i.destination)}catch(c){console.warn("[PcmAudioPipeline] AudioWorklet not supported, using ScriptProcessor fallback:",c),a=i.createScriptProcessor(4096,1,1);const f=i.sampleRate/16e3;a.onaudioprocess=p=>{const g=p.inputBuffer.getChannelData(0);let S=0;const v=Math.floor(g.length/f),d=new Int16Array(v);for(let M=0;M<v;M++){const E=Math.floor(M*f),b=Math.max(-1,Math.min(1,g[E]||0));d[M]=b<0?b*32768:b*32767,S+=b*b}const x=new Uint8Array(d.buffer),y=Math.sqrt(S/v);e(x,y)};const u=i.createGain();u.gain.value=0,r.connect(a),a.connect(u),u.connect(i.destination)}return{context:i,stream:t,stop:()=>{try{s&&(s.port.onmessage=null,s.disconnect()),a&&(a.onaudioprocess=null,a.disconnect()),r.disconnect(),i.state!=="closed"&&i.close().catch(()=>{}),o&&URL.revokeObjectURL(o),t.getTracks().forEach(c=>c.stop())}catch{}}}}class m2{constructor(e){vt(this,"session",{state:"IDLE",listening:!1,ttsPlaying:!1,userSpeechDetected:!1,bargeInCount:0});vt(this,"recognizer",null);vt(this,"isRecognizing",!1);vt(this,"options");vt(this,"isMounted",!0);vt(this,"silenceTimer",null);vt(this,"sleepTimer",null);vt(this,"isAwake",!1);vt(this,"lastDispatchedText","");vt(this,"lastDispatchedTime",0);vt(this,"lastWakeTime",0);vt(this,"wakeTtlMs",0);vt(this,"pcmPipeline",null);vt(this,"pcmAudioChunks",[]);vt(this,"isLocalRecording",!1);vt(this,"isSpeakingLocally",!1);vt(this,"isPttHeld",!1);vt(this,"lastSpeechTime",0);vt(this,"speechStartTime",0);vt(this,"activeSpeechFrames",0);vt(this,"isTranscribing",!1);this.options=e}updateCallbacks(e){this.options={...this.options,...e}}getSession(){return{...this.session}}initSpeechRecognition(){const e=typeof window<"u"&&(!!window.electronAPI||navigator.userAgent.includes("Electron")),n=window.SpeechRecognition||window.webkitSpeechRecognition;if(e||!n)return console.info("[VoiceSessionController] Initializing Local Whisper 16kHz PCM pipeline."),this.startLocalWhisper(),!0;const i=new n;return i.continuous=!0,i.interimResults=!0,i.maxAlternatives=1,i.lang=navigator.language||"en-US",i.onstart=()=>{this.isRecognizing=!0,console.log("[VoiceSessionController] SpeechRecognition started successfully.")},i.onaudiostart=()=>{console.log("[VoiceSessionController] Microphone audio stream active.")},i.onspeechstart=()=>{console.log("[VoiceSessionController] Speech detected by microphone.")},i.onresult=r=>{let s="",a="";for(let l=r.resultIndex;l<r.results.length;++l)r.results[l].isFinal?a+=r.results[l][0].transcript:s+=r.results[l][0].transcript;const o=this.cleanIndianEnglish((a||s).trim());o&&this.handleIncomingSpeech(o,!!a.trim())},i.onerror=r=>{const s=(r==null?void 0:r.error)||r;console.warn("[VoiceSessionController] STT notice:",s),s==="not-allowed"?(alert("Microphone permission denied. Please allow microphone access in your browser address bar."),this.setVoiceActive(!1)):(s==="network"||s==="audio-capture"||s==="service-not-allowed")&&(console.info("[VoiceSessionController] WebSpeech network error; switching to Local Whisper audio recorder..."),this.startLocalWhisper())},i.onend=()=>{this.isRecognizing=!1,console.log("[VoiceSessionController] SpeechRecognition ended."),this.session.listening&&this.isMounted&&setTimeout(()=>{if(this.session.listening&&this.isMounted&&!this.isRecognizing&&this.recognizer)try{this.recognizer.start()}catch(r){console.debug("[VoiceSessionController] Restart notice:",r)}},80)},this.recognizer=i,!0}getIsAwake(){return this.isAwake}setAwake(e){this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.isAwake=e,e?(this.lastWakeTime=Date.now(),this.wakeTtlMs>0&&(this.sleepTimer=setTimeout(()=>{this.session.state!=="SPEAKING"&&this.session.state!=="PROCESSING"&&(console.log("[VoiceSessionController] Conversational window expired. Returning to standby."),this.setAwake(!1))},this.wakeTtlMs)),!this.session.ttsPlaying&&this.session.state!=="PROCESSING"&&this.updateState("LISTENING")):(console.log("[VoiceSessionController] FRIDAY is now in STANDBY. Awaiting wake word."),!this.session.ttsPlaying&&this.session.state!=="PROCESSING"&&this.updateState("IDLE"))}setStandby(e){this.setAwake(!e)}renewWakeWindow(){this.isAwake&&(this.lastWakeTime=Date.now(),this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.wakeTtlMs>0&&(this.sleepTimer=setTimeout(()=>{this.session.state!=="SPEAKING"&&this.session.state!=="PROCESSING"&&(console.log("[VoiceSessionController] Conversational window expired. Returning to standby."),this.setAwake(!1))},this.wakeTtlMs)))}restoreIdleOrListeningState(){this.session.ttsPlaying?this.updateState("SPEAKING"):this.session.listening&&this.isAwake?this.updateState("LISTENING"):this.updateState("IDLE")}async setVoiceActive(e){if(this.session.listening=e,e){try{navigator.mediaDevices&&navigator.mediaDevices.getUserMedia&&(await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:!0,noiseSuppression:!0,autoGainControl:!0}})).getTracks().forEach(i=>i.stop())}catch(n){console.warn("[VoiceSessionController] getUserMedia error:",n),alert("Could not access microphone. Please allow microphone permissions in your browser."),this.session.listening=!1,this.updateState("IDLE");return}if(this.recognizer?this.isLocalRecording||this.startLocalWhisper():this.initSpeechRecognition(),this.recognizer&&!this.isRecognizing)try{this.recognizer.start()}catch(n){console.debug("[VoiceSessionController] start notice:",n)}this.setAwake(!0),this.updateState("LISTENING"),en("/api/voice/standby",{standby:!1}).catch(()=>{})}else{if(this.setAwake(!1),this.stopLocalWhisper(),this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null),this.recognizer&&this.isRecognizing)try{this.recognizer.stop()}catch{}this.isRecognizing=!1,this.options.onTranscriptChange(""),this.updateState(this.session.ttsPlaying?"SPEAKING":"IDLE")}}dispatchVoiceCommand(e,n=null,i=!1){var l;const r=(e||"").trim();if(!r)return;const s=Date.now(),a=r.toLowerCase().trim(),o=(this.lastDispatchedText||"").toLowerCase().trim();if(this.lastDispatchedText&&s-this.lastDispatchedTime<3500&&(a===o||a.startsWith(o)||o.startsWith(a)||a.includes(o)&&o.length>5||o.includes(a)&&a.length>5)){console.log("[VoiceSessionController] Duplicate speech event ignored:",r);return}if(this.lastDispatchedText=r,this.lastDispatchedTime=s,this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null),this.options.onTranscriptChange(""),i?this.setAwake(!1):this.setAwake(!0),n){const h=r.toLowerCase().indexOf(n);let f="";if(h!==-1){const u=r.substring(0,h).replace(/[,\s.!?-]+$/,"").trim(),p=r.substring(h+n.length).replace(/^[,\s.!?-]+/,"").trim(),S=/^(?:hey|hi|ok|okay|alright|so|well|um|uh|please)$/i.test(u)?"":u;S&&p?f=`${S} ${p}`.trim():p?f=p:S&&(f=/^(?:close|minimize|maximize|hide|show|quit|exit|restart)$/i.test(S)?r.trim():S)}f?(console.log("[VoiceSessionController] Wake word + command detected. Dispatching command:",f),this.options.onVoiceCommand(f)):(console.log("[VoiceSessionController] Wake word alone detected. Dispatching wake greeting."),this.options.onVoiceCommand("Hey Friday"))}else console.log("[VoiceSessionController] Follow-up voice turn dispatched:",r),this.options.onVoiceCommand(r);try{(l=this.recognizer)==null||l.abort()}catch{}}handleIncomingSpeech(e,n,i=!1){const r=e.toLowerCase().trim();if(r.split(/\s+/).length>2&&Sn.evaluate(e,this.session.ttsPlaying).isEcho)return;const s=["stop","shut up","be quiet","cancel","halt","quiet","silence","never mind","nevermind","forget it","that's enough","thats enough","that is enough","enough","okay that's enough","ok that's enough","okay stop","ok stop","stop talking","please stop","alright that's enough","that will do","that'll do","hush","shh","shut down","cut it out","stop it"];if((!/\b(timer|timers|alarm|alarms|reminder|reminders|recording|music|media|video|song|playback|download|pc|computer|laptop|system)\b/i.test(r)&&s.some(y=>r===y||r.endsWith(` ${y}`)||r.startsWith(`${y} `)||r.includes(` ${y} `))||/\b(that'?s enough|that is enough|stop talking|be quiet|shut up)\b/i.test(r))&&(this.session.ttsPlaying||this.isAwake)){console.log("[VoiceSessionController] Fast hard stop recognized:",r),this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null),this.triggerBargeIn("stop_phrase",this.isAwake),this.options.onTranscriptChange("");return}["pause","hold on","wait a second","wait a minute","hold up"].some(y=>r===y||r.startsWith(`${y} `)||r.endsWith(` ${y}`))&&this.session.ttsPlaying&&this.isAwake&&(console.log("[VoiceSessionController] Pause phrase over active speech. Silencing speakers."),this.triggerBargeIn("pause_phrase",!0));const h=/\b(computer|pc|laptop|system|windows|machine|desktop)\b/i.test(r),f=!h&&/^(?:(?:hey|ok|okay|hi|alright|great|good|fine|nothing|well|so)[\s,]+)*(?:friday[\s,]+)?(?:please\s+|just\s+|now\s+)*(?:go\s+to\s+stand\s*by(?:\s+mode)?|stand\s*by(?:\s+mode|\s+for\s+now)?|go\s+to\s+sleep|sleep\s+(?:mode|now|for\s+now)|that'?s\s+all(?:\s+for\s+now)?)(?:[\s,]+friday)?[.!?]*$/i.test(r),u=!h&&/(?:\s*,\s*|\s+(?:and|then)\s+)(?:please\s+)?(?:go\s+to\s+stand\s*by(?:\s+mode)?|stand\s*by(?:\s+mode|\s+for\s+now)?|that'?s\s+all(?:\s+for\s+now)?)[.!?]*$/i.test(r);if(Sn.evaluate(e,this.session.ttsPlaying).isEcho)return;const g=["hey friday","hi friday","ok friday","okay friday","friday","yo friday","hello friday"];let S=null;const v=r.replace(/[,\.:!?-]+/g," ").replace(/\s+/g," ").trim();for(const y of g)if(v===y||v.startsWith(y+" ")){S=y;break}if(!S)for(const y of g){const M=v.indexOf(y);if(M!==-1&&(M===0||v[M-1]===" ")){S=y;break}}const d=Date.now(),x=this.isAwake&&(this.wakeTtlMs<=0||d-this.lastWakeTime<this.wakeTtlMs);if(this.session.ttsPlaying){if(!S&&!x){console.log("[VoiceSessionController] Mic bleed/noise while TTS playing in standby suppressed:",e);return}console.log("[VoiceSessionController] Authorized user barged in over TTS:",e),this.triggerBargeIn("speech_onset",!0),this.setAwake(!0)}if(f){this.isAwake||S?this.dispatchVoiceCommand(e,null,!0):this.restoreIdleOrListeningState();return}if(S)u?this.setAwake(!1):this.setAwake(!0),this.options.onTranscriptChange(e);else if(x||i)u?this.setAwake(!1):(this.setAwake(!0),this.renewWakeWindow()),this.options.onTranscriptChange(e);else{this.isAwake&&this.setAwake(!1),this.restoreIdleOrListeningState(),e.length>2&&(this.options.onTranscriptChange('Say "Hey Friday" to wake...'),this.silenceTimer&&clearTimeout(this.silenceTimer),this.silenceTimer=setTimeout(()=>{this.options.onTranscriptChange("")},1500));return}if(n&&e.trim().length>0)this.dispatchVoiceCommand(e,S,u);else if(e.trim().length>0){this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null);const M=!!(S&&(v===S||v.replace(S,"").trim().length===0))?1400:650;this.silenceTimer=setTimeout(()=>{this.session.listening&&this.isMounted&&e.trim().length>0&&(console.log("[VoiceSessionController] Silence pause detected; fast finalizing speech."),this.dispatchVoiceCommand(e,S,u))},M)}}triggerBargeIn(e="user_speech",n=!0){this.session.bargeInCount++,this.session.ttsPlaying=!1,Sn.setActiveTtsChunk(""),hf(e==="stop_phrase"),n&&this.setAwake(!0),this.updateState(n?"BARGE_IN":"IDLE"),setTimeout(()=>{this.restoreIdleOrListeningState()},80)}onTtsStarted(e,n){this.session.ttsPlaying=!0,this.session.currentTtsSessionId=e,this.session.lastAssistantText=n,Sn.registerSpokenText(n),Sn.setActiveTtsChunk(n),this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.updateState("SPEAKING")}onTtsChunkStarted(e,n){this.session.ttsPlaying=!0,this.session.currentTtsSessionId=e,Sn.setActiveTtsChunk(n),Sn.registerSpokenText(n)}onTtsFinished(e){(this.session.currentTtsSessionId===e||!e)&&(this.session.ttsPlaying=!1,this.session.currentTtsSessionId=void 0,Sn.notifyTtsFinished(),this.isAwake?(this.renewWakeWindow(),this.updateState("LISTENING")):this.updateState("IDLE"))}onTtsCancelled(e){e&&this.session.currentTtsSessionId&&this.session.currentTtsSessionId!==e||(this.session.ttsPlaying=!1,this.session.currentTtsSessionId=void 0,Sn.notifyTtsFinished(),this.isAwake?(this.renewWakeWindow(),this.updateState("LISTENING")):this.updateState("IDLE"))}onWakeDetected(){this.setAwake(!0)}onAgentProcessing(){this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.updateState("PROCESSING")}onAgentCompleted(e){Sn.registerSpokenText(e),this.session.ttsPlaying||(this.isAwake?(this.renewWakeWindow(),this.updateState("LISTENING")):this.updateState("IDLE"))}updateState(e){this.session.state=e,this.options.onStateChange(e)}cleanIndianEnglish(e){let n=e||"";return n=n.replace(/\b(u\s*tube|you\s*tube|ytube)\b/gi,"YouTube"),n=n.replace(/\b(whats\s*app|whatsaap|whatapp)\b/gi,"WhatsApp"),n=n.replace(/\b(v\s*s\s*code|visual\s*studio\s*code)\b/gi,"VS Code"),n=n.replace(/\b(fraiday|fridey|frieday|priday)\b/gi,"Friday"),n=n.replace(/\b(google\s*crome|crome)\b/gi,"Google Chrome"),n}async startLocalWhisper(){if(!this.isLocalRecording)try{const e=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:!0,noiseSuppression:!0,autoGainControl:!0}});this.isLocalRecording=!0;const n=.032,i=.048,r=360,s=120,a=120,o=5500,l=15e3;let c=0,h=0,f=[],u=0;const p=Math.round(r*32);this.pcmPipeline=await p2(e,(g,S)=>{var M,E;if(!this.session.listening||!this.isMounted)return;(E=(M=this.options).onAudioLevel)==null||E.call(M,S);const v=Date.now(),d=Math.max(1,g.byteLength/32);if(this.isPttHeld){this.pcmAudioChunks.push(g),this.activeSpeechFrames+=1;return}const x=this.session.ttsPlaying?i:n,y=this.session.ttsPlaying?380:this.isAwake?720:420;if(S>x)if(c+=d,this.lastSpeechTime=v,!this.isSpeakingLocally&&c>=s&&(this.isSpeakingLocally=!0,this.speechStartTime=v,h=c,this.activeSpeechFrames=1,this.pcmAudioChunks=[...f],f=[],u=0,this.isAwake&&!this.session.ttsPlaying&&(this.options.onTranscriptChange("Listening..."),this.updateState("LISTENING"))),this.isSpeakingLocally){h+=d,this.activeSpeechFrames+=1,this.pcmAudioChunks.push(g);const b=this.isAwake?l:o;v-this.speechStartTime>b&&(this.isSpeakingLocally=!1,c=0,f=[],u=0,this.isAwake?this.sendPcmChunksToBackend():(this.pcmAudioChunks=[],this.activeSpeechFrames=0),h=0)}else for(f.push(g),u+=g.byteLength;u>p&&f.length>1;){const b=f.shift();b&&(u-=b.byteLength)}else if(c=0,this.isSpeakingLocally)this.pcmAudioChunks.push(g),v-this.lastSpeechTime>y&&(this.isSpeakingLocally=!1,f=[],u=0,h>=a?this.sendPcmChunksToBackend():(this.pcmAudioChunks=[],this.restoreIdleOrListeningState()),h=0,this.activeSpeechFrames=0);else for(f.push(g),u+=g.byteLength;u>p&&f.length>1;){const b=f.shift();b&&(u-=b.byteLength)}}),console.log("[VoiceSessionController] Ultra-Fast 16kHz PCM AudioWorklet online.")}catch(e){console.warn("[VoiceSessionController] Could not start PCM Audio Pipeline:",e),this.isLocalRecording=!1}}async sendPcmChunksToBackend(e=!1){if(this.pcmAudioChunks.length===0)return;const n=[...this.pcmAudioChunks];this.pcmAudioChunks=[];let i=0;for(let a=0;a<n.length;a++)i+=n[a].byteLength;if(i<11200){this.restoreIdleOrListeningState();return}if(this.isTranscribing&&!e){this.restoreIdleOrListeningState();return}const r=new Uint8Array(i);let s=0;for(let a=0;a<n.length;a++)r.set(n[a],s),s+=n[a].byteLength;this.isAwake&&!this.session.ttsPlaying&&(this.options.onTranscriptChange("Transcribing voice..."),this.updateState("PROCESSING")),this.isTranscribing=!0;try{let a=await yi();const o=this.options.getApiBase(),l={"Content-Type":"audio/pcm"};a&&(l["X-Friday-Token"]=a);const c=a?`${o}/api/voice/transcribe?token=${encodeURIComponent(a)}`:`${o}/api/voice/transcribe`;let h=await fetch(c,{method:"POST",headers:l,body:r});if(h.status===401||h.status===403){a=await yi(!0),a&&(l["X-Friday-Token"]=a);const f=a?`${o}/api/voice/transcribe?token=${encodeURIComponent(a)}`:`${o}/api/voice/transcribe`;h=await fetch(f,{method:"POST",headers:l,body:r})}if(h.ok){const f=await h.json(),u=(f.text||f.transcript||"").trim();if(u&&u!=="[speech engine unavailable]"){const p=this.cleanIndianEnglish(u);this.isAwake&&this.options.onTranscriptChange(p),this.handleIncomingSpeech(p,!0,e)}else this.isAwake&&this.options.onTranscriptChange(""),this.restoreIdleOrListeningState()}else console.warn("[LocalWhisper] Transcribe HTTP error:",h.status),this.options.onTranscriptChange(""),this.restoreIdleOrListeningState()}catch(a){console.warn("[LocalWhisper] Transcribe error:",a),this.options.onTranscriptChange(""),this.restoreIdleOrListeningState()}finally{this.isTranscribing=!1}}pttHold(){this.session.listening||this.setVoiceActive(!0),this.isPttHeld=!0,this.pcmAudioChunks=[],this.options.onTranscriptChange("Listening (PTT held)..."),this.updateState("LISTENING")}pttRelease(){this.isPttHeld&&(this.isPttHeld=!1,this.sendPcmChunksToBackend(!0))}stopLocalWhisper(){if(this.pcmPipeline){try{this.pcmPipeline.stop()}catch{}this.pcmPipeline=null}this.isLocalRecording=!1,this.isSpeakingLocally=!1,this.isPttHeld=!1,this.pcmAudioChunks=[]}destroy(){var e;this.isMounted=!1,this.stopLocalWhisper(),this.sleepTimer&&(clearTimeout(this.sleepTimer),this.sleepTimer=null),this.silenceTimer&&(clearTimeout(this.silenceTimer),this.silenceTimer=null);try{(e=this.recognizer)==null||e.stop()}catch{}}}const g2=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t};function x2({isVoiceActive:t,setIsVoiceActive:e,onVoiceCommand:n,isSpeakingRef:i,lastSpokenTextRef:r,onStateChange:s}){const[a,o]=j.useState(()=>{try{return localStorage.getItem("friday_voice_mode")==="true"}catch{return!1}}),l=t!==void 0?t:a,c=e||o,[h,f]=j.useState(""),[u,p]=j.useState(0),g=j.useRef(null),S=j.useRef(n),v=j.useRef(s);j.useEffect(()=>{S.current=n,v.current=s});const d=j.useCallback(T=>{switch(T){case"SPEAKING":return"speaking";case"PROCESSING":return"thinking";case"BARGE_IN":case"LISTENING":return"listening";case"IDLE":default:return"idle"}},[]);j.useEffect(()=>{const T=new m2({onStateChange:D=>{var G;const V=d(D);(G=v.current)==null||G.call(v,V)},onVoiceCommand:D=>{var V;(V=S.current)==null||V.call(S,D)},onTranscriptChange:D=>{f(D)},onAudioLevel:D=>{p(D)},getApiBase:g2});return T.initSpeechRecognition(),g.current=T,localStorage.getItem("friday_voice_mode")==="true"&&T.setVoiceActive(!0).catch(()=>{}),()=>{T.destroy(),g.current=null}},[d]),j.useEffect(()=>{const T=r.current;T&&(Sn.registerSpokenText(T),i.current&&Sn.setActiveTtsChunk(T))},[r,i]);const x=j.useCallback((T,D)=>{var V;(V=g.current)==null||V.onTtsStarted(T,D)},[]),y=j.useCallback((T,D)=>{var V;(V=g.current)==null||V.onTtsChunkStarted(T,D)},[]),M=j.useCallback(T=>{var D;(D=g.current)==null||D.onTtsFinished(T)},[]),E=j.useCallback(T=>{var D;(D=g.current)==null||D.onTtsCancelled(T)},[]),b=j.useCallback(()=>{var T;(T=g.current)==null||T.onWakeDetected()},[]),C=j.useCallback(T=>{var D;(D=g.current)==null||D.setStandby(T)},[]),_=j.useCallback(()=>{var T;(T=g.current)==null||T.pttHold()},[]),R=j.useCallback(()=>{var T;(T=g.current)==null||T.pttRelease()},[]),L=j.useCallback(async()=>{const T=g.current;if(!T){alert("Speech recognition is not supported in this browser. Please use Chrome or Edge.");return}if(l){c(!1);try{localStorage.setItem("friday_voice_mode","false")}catch{}await T.setVoiceActive(!1),f("")}else{c(!0);try{localStorage.setItem("friday_voice_mode","true")}catch{}await T.setVoiceActive(!0),f("")}},[l,c]);return{isVoiceActive:l,voiceTranscript:h,audioLevel:u,toggleMicrophone:L,pttHold:_,pttRelease:R,onTtsStarted:x,onTtsChunkStarted:y,onTtsFinished:M,onTtsCancelled:E,onWakeDetected:b,setStandby:C}}const v2=({isOpen:t,onClose:e,onRunBriefing:n})=>{const[i,r]=j.useState(null),[s,a]=j.useState(""),[o,l]=j.useState([]),[c,h]=j.useState(""),[f,u]=j.useState(null),[p,g]=j.useState(!1),S=async()=>{var E;try{const[b,C]=await Promise.all([fetch(`${Tn()}/api/daily/status`),fetch(`${Tn()}/api/daily/rules`)]),_=await b.json();_.success&&(r(_),a(((E=_.second_brain)==null?void 0:E.path)||""));const R=await C.json();R.success&&Array.isArray(R.rules)&&l(R.rules)}catch{u("Could not load daily status.")}};if(j.useEffect(()=>{t&&(u(null),S())},[t]),!t)return null;const v=async E=>{E.preventDefault(),g(!0),u(null);try{const C=await(await en("/api/daily/second-brain",{folder_path:s.trim(),create_structure:!0})).json();C.success?(u(C.configured?`Second Brain connected: ${C.path}`:"Second Brain vault disconnected."),await S()):u(C.error||"Failed to configure Second Brain.")}catch{u("Failed to update Second Brain vault.")}finally{g(!1)}},d=async()=>{g(!0),u(null);try{const b=await(await en("/api/daily/cache/clear",{})).json();b.success&&(u(`Cleared ${b.deleted??0} cached instant commands.`),await S())}catch{u("Failed to clear command cache.")}finally{g(!1)}},x=async()=>{const E=!(i!=null&&i.clipboard_sentry_enabled);g(!0);try{(await(await en("/api/daily/clipboard-sentry",{enabled:E})).json()).success&&(u(E?"Clipboard Sentry enabled.":"Clipboard Sentry disabled."),await S())}catch{u("Failed to toggle Clipboard Sentry.")}finally{g(!1)}},y=async E=>{if(E.preventDefault(),!!c.trim()){g(!0);try{(await(await en("/api/daily/rules",{rule:c.trim(),category:"general"})).json()).success&&(h(""),await S())}catch{u("Failed to add rule.")}finally{g(!1)}}},M=async E=>{g(!0);try{const b=await yi();await fetch(`${Tn()}/api/daily/rules/${encodeURIComponent(E)}`,{method:"DELETE",headers:b?{"X-Friday-Token":b}:{}}),await S()}catch{u("Failed to delete rule.")}finally{g(!1)}};return m.jsx("div",{className:"fixed inset-0 z-50 flex items-center justify-center bg-slate-950/70 backdrop-blur-sm p-3",children:m.jsxs("div",{className:"w-full max-w-md rounded-2xl border border-cyan-500/30 bg-slate-950/90 backdrop-blur-2xl shadow-2xl p-4 text-slate-100 space-y-4",children:[m.jsxs("div",{className:"flex items-center justify-between border-b border-slate-800/80 pb-2.5",children:[m.jsxs("div",{className:"flex items-center gap-2",children:[m.jsx(Eh,{className:"w-4 h-4 text-cyan-400"}),m.jsx("h2",{className:"text-xs font-mono font-bold uppercase tracking-wider text-cyan-300",children:"Daily Assistant & Health"})]}),m.jsx("button",{type:"button",onClick:e,className:"p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/80",children:m.jsx(ni,{className:"w-4 h-4"})})]}),m.jsxs("div",{className:"grid grid-cols-2 gap-2 text-[11px] font-mono",children:[m.jsxs("div",{className:"p-2.5 rounded-xl bg-slate-900/80 border border-slate-800/80",children:[m.jsx("div",{className:"text-slate-400 mb-1",children:"Whisper STT"}),m.jsxs("div",{className:"flex items-center gap-1.5 text-slate-100",children:[i!=null&&i.stt.available?m.jsx(Th,{className:"w-3.5 h-3.5 text-emerald-400 shrink-0"}):m.jsx(bh,{className:"w-3.5 h-3.5 text-amber-400 shrink-0"}),m.jsx("span",{className:"truncate",children:i?`${i.stt.device} (${i.stt.compute_type})`:"..."})]})]}),m.jsxs("div",{className:"p-2.5 rounded-xl bg-slate-900/80 border border-slate-800/80",children:[m.jsx("div",{className:"text-slate-400 mb-1",children:"Active Router"}),m.jsx("div",{className:"truncate text-cyan-300",children:i?`${i.model.provider}:${i.model.name}`:"..."})]})]}),m.jsxs("form",{onSubmit:v,className:"space-y-2",children:[m.jsxs("label",{className:"flex items-center gap-1.5 text-[11px] font-mono text-slate-300",children:[m.jsx(OT,{className:"w-3.5 h-3.5 text-cyan-400"}),m.jsx("span",{children:"Second Brain Markdown Vault"})]}),m.jsxs("div",{className:"flex items-center gap-2",children:[m.jsx("input",{type:"text",value:s,onChange:E=>a(E.target.value),placeholder:"e.g. D:\\Notes\\SecondBrain",className:"flex-1 bg-slate-900/90 border border-slate-800 focus:border-cyan-500/60 rounded-xl px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"}),m.jsx("button",{type:"submit",disabled:p,className:"px-3 py-1.5 rounded-xl text-xs font-mono bg-cyan-500/20 border border-cyan-500/40 text-cyan-200 hover:bg-cyan-500/30 disabled:opacity-50",children:"Save"})]})]}),m.jsxs("div",{className:"space-y-2 pt-1 border-t border-slate-800/80",children:[m.jsxs("div",{className:"flex items-center justify-between text-[11px] font-mono text-slate-300",children:[m.jsxs("span",{children:["Learned Rules (",o.length,")"]}),m.jsxs("button",{type:"button",onClick:x,disabled:p,className:`flex items-center gap-1 px-2 py-0.5 rounded-lg border text-[10px] ${i!=null&&i.clipboard_sentry_enabled?"bg-emerald-500/20 border-emerald-500/40 text-emerald-200":"bg-slate-900 border-slate-700 text-slate-400"}`,title:"Monitor copied tracebacks/JSON/code for instant help",children:[m.jsx(PT,{className:"w-3 h-3"}),"Clipboard Sentry: ",i!=null&&i.clipboard_sentry_enabled?"ON":"OFF"]})]}),m.jsxs("form",{onSubmit:y,className:"flex items-center gap-2",children:[m.jsx("input",{type:"text",value:c,onChange:E=>h(E.target.value),placeholder:"e.g. Always keep answers under 2 sentences",className:"flex-1 bg-slate-900/90 border border-slate-800 focus:border-cyan-500/60 rounded-xl px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"}),m.jsx("button",{type:"submit",disabled:p||!c.trim(),className:"p-1.5 rounded-xl bg-cyan-500/20 border border-cyan-500/40 text-cyan-200 hover:bg-cyan-500/30 disabled:opacity-40",title:"Add Rule",children:m.jsx(to,{className:"w-4 h-4"})})]}),o.length>0&&m.jsx("div",{className:"max-h-24 overflow-y-auto space-y-1 pr-1",children:o.map(E=>m.jsxs("div",{className:"flex items-center justify-between gap-2 px-2.5 py-1 rounded-lg bg-slate-900/70 border border-slate-800/80 text-[11px] text-slate-200",children:[m.jsx("span",{className:"truncate",children:E.rule}),m.jsx("button",{type:"button",onClick:()=>M(E.id),className:"text-slate-400 hover:text-rose-300 shrink-0",title:"Remove rule",children:m.jsx(ni,{className:"w-3 h-3"})})]},E.id))})]}),m.jsxs("div",{className:"flex items-center justify-between gap-2 pt-1 border-t border-slate-800/80",children:[m.jsxs("div",{className:"text-[11px] font-mono text-slate-400",children:["Instant Cache: ",m.jsx("span",{className:"text-slate-200",children:(i==null?void 0:i.command_cache.count)??0})," cmds (",m.jsx("span",{className:"text-cyan-300",children:(i==null?void 0:i.command_cache.total_hits)??0})," hits)"]}),m.jsxs("div",{className:"flex items-center gap-2",children:[m.jsxs("button",{type:"button",onClick:d,disabled:p,className:"flex items-center gap-1 px-2.5 py-1.5 rounded-xl text-[11px] font-mono bg-slate-900 border border-slate-700 text-slate-300 hover:text-rose-300 hover:border-rose-500/40",children:[m.jsx(pv,{className:"w-3 h-3"}),"Clear"]}),m.jsxs("button",{type:"button",onClick:()=>{e(),n()},className:"flex items-center gap-1 px-2.5 py-1.5 rounded-xl text-[11px] font-mono bg-cyan-500/20 border border-cyan-500/40 text-cyan-200 hover:bg-cyan-500/30",children:[m.jsx(Xr,{className:"w-3 h-3"}),"Briefing"]})]})]}),f&&m.jsx("div",{className:"text-[11px] font-mono px-3 py-2 rounded-xl bg-slate-900/90 border border-cyan-500/30 text-cyan-200",children:f})]})})},c0=({timers:t,onCancel:e,onDismiss:n,onAddOneMinute:i,onPause:r,onResume:s})=>{const[a,o]=j.useState(!1);if(t.length===0)return null;const l=c=>{const h=Math.floor(c/3600),f=Math.floor(c%3600/60),u=c%60;return h>0?`${h.toString().padStart(2,"0")}:${f.toString().padStart(2,"0")}:${u.toString().padStart(2,"0")}`:`${f.toString().padStart(2,"0")}:${u.toString().padStart(2,"0")}`};return m.jsxs("div",{className:"w-full max-w-xl mx-auto mb-2 pointer-events-auto z-30 transition-all duration-300 animate-in fade-in slide-in-from-bottom-3 font-mono",children:[t.length>1&&m.jsxs("div",{className:"flex items-center justify-between px-3 py-1 mb-1 rounded-xl bg-slate-900/80 border border-slate-800 text-[10px] text-slate-400 backdrop-blur-md",children:[m.jsxs("div",{className:"flex items-center gap-1.5 text-cyan-400",children:[m.jsx(ff,{className:"w-3 h-3"}),m.jsxs("span",{className:"font-bold tracking-wider uppercase",children:["Active Timers (",t.length,")"]})]}),m.jsxs("button",{onClick:()=>o(!a),className:"flex items-center gap-1 text-slate-400 hover:text-white transition-colors",children:[m.jsx("span",{children:a?"Expand":"Collapse"}),a?m.jsx($s,{className:"w-3 h-3"}):m.jsx(lv,{className:"w-3 h-3"})]})]}),m.jsx("div",{className:`space-y-2 ${a?"hidden":"block"}`,children:t.map(c=>{const h=c.timer_type==="alarm",f=c.is_expired||c.remaining_seconds===0,u=!f&&!!c.is_paused,p=22,g=2*Math.PI*p,S=Math.max(1,c.total_seconds||c.remaining_seconds||60),v=Math.max(0,S-c.remaining_seconds),d=f?1:Math.min(1,Math.max(0,v/S)),x=g*(1-d);return m.jsxs("div",{className:`relative overflow-hidden rounded-2xl border backdrop-blur-xl p-3 sm:p-3.5 transition-all shadow-2xl ${f?"bg-rose-950/80 border-rose-500/80 shadow-rose-500/30 animate-pulse":u?"bg-slate-950/90 border-amber-500/60 shadow-amber-500/20":h?"bg-amber-950/40 border-amber-500/40 shadow-amber-500/20":"bg-slate-950/85 border-cyan-500/40 shadow-cyan-500/20"}`,children:[!f&&m.jsx("div",{className:`absolute bottom-0 left-0 h-1 transition-all duration-1000 ease-linear ${u?"bg-amber-400 opacity-60":"bg-gradient-to-r from-cyan-500 via-blue-500 to-indigo-500 opacity-60"}`,style:{width:`${Math.round(d*100)}%`}}),m.jsxs("div",{className:"flex items-center justify-between gap-3",children:[m.jsxs("div",{className:"relative w-12 h-12 flex-shrink-0 flex items-center justify-center",children:[m.jsxs("svg",{className:"w-12 h-12 -rotate-90 transform",viewBox:"0 0 52 52",children:[m.jsx("circle",{cx:"26",cy:"26",r:p,className:"stroke-slate-800",strokeWidth:"3.5",fill:"transparent"}),m.jsx("circle",{cx:"26",cy:"26",r:p,className:`transition-all duration-1000 ease-linear ${f?"stroke-rose-500":u||h?"stroke-amber-400":"stroke-cyan-400"}`,strokeWidth:"3.5",strokeDasharray:g,strokeDashoffset:x,strokeLinecap:"round",fill:"transparent"})]}),m.jsx("div",{className:"absolute inset-0 flex items-center justify-center pointer-events-none",children:f?m.jsx(RT,{className:"w-4 h-4 text-rose-300 animate-bounce"}):u?m.jsx(e0,{className:"w-4 h-4 text-amber-300"}):h?m.jsx(LT,{className:"w-4 h-4 text-amber-300"}):m.jsx(ff,{className:"w-4 h-4 text-cyan-300"})})]}),m.jsxs("div",{className:"flex-1 min-w-0",children:[m.jsxs("div",{className:"flex items-center gap-2 mb-0.5",children:[m.jsx("span",{className:`text-[9px] px-1.5 py-0.2 rounded border font-bold uppercase tracking-wider ${f?"bg-rose-900/80 border-rose-500/60 text-rose-200":u?"bg-amber-950/80 border-amber-500/60 text-amber-300":h?"bg-amber-900/60 border-amber-500/40 text-amber-300":"bg-cyan-950/80 border-cyan-500/40 text-cyan-300"}`,children:f?"TIME'S UP":u?"PAUSED":h?"ALARM":"TIMER"}),!f&&(u?m.jsxs("span",{className:"flex items-center gap-1 text-[10px] text-amber-400 font-sans",children:[m.jsx("span",{className:"w-1.5 h-1.5 rounded-full bg-amber-400"}),m.jsx("span",{children:"Frozen"})]}):m.jsxs("span",{className:"flex items-center gap-1 text-[10px] text-slate-400 font-sans",children:[m.jsx("span",{className:"w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping"}),m.jsx("span",{className:"text-slate-300",children:"Counting"})]}))]}),m.jsxs("div",{className:"flex items-baseline gap-2",children:[m.jsx("span",{className:`text-xl sm:text-2xl font-bold tracking-wider leading-none font-mono ${f?"text-rose-300 font-extrabold animate-pulse":u?"text-amber-200":"text-white"}`,children:f?"00:00":l(c.remaining_seconds)}),m.jsx("span",{className:"text-xs text-slate-300 truncate font-sans",children:c.message})]})]}),m.jsx("div",{className:"flex items-center gap-1.5 flex-shrink-0",children:f?m.jsxs("button",{onClick:()=>n(c.id),className:"px-3 py-1.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold flex items-center gap-1.5 transition-all shadow-lg shadow-rose-950/50 hover:scale-105",children:[m.jsx(Th,{className:"w-3.5 h-3.5"}),m.jsx("span",{children:"Dismiss"})]}):m.jsxs(m.Fragment,{children:[m.jsx("button",{type:"button",onClick:()=>{u?s==null||s(c.id):r==null||r(c.id)},title:u?"Resume timer":"Pause timer",className:`p-1.5 rounded-xl border transition-all hover:scale-105 active:scale-95 ${u?"bg-amber-500/20 text-amber-300 border-amber-500/50 hover:bg-amber-500/30":"text-slate-300 hover:text-cyan-300 glass-panel border-slate-700/80 hover:border-cyan-500/50"}`,children:u?m.jsx(dv,{className:"w-3.5 h-3.5 fill-current"}):m.jsx(e0,{className:"w-3.5 h-3.5"})}),m.jsxs("button",{type:"button",onClick:()=>i(c.id),title:"Add 1 minute",className:"px-2 py-1 rounded-xl glass-panel border border-slate-700/80 hover:border-cyan-500/50 text-slate-300 hover:text-cyan-300 text-[11px] font-bold flex items-center gap-0.5 transition-all hover:scale-105 active:scale-95",children:[m.jsx(to,{className:"w-3 h-3 text-cyan-400"}),m.jsx("span",{children:"1m"})]}),m.jsx("button",{type:"button",onClick:()=>e(c.id),title:"Cancel timer",className:"p-1.5 rounded-xl text-slate-400 hover:text-rose-300 hover:bg-rose-950/40 border border-transparent hover:border-rose-500/30 transition-all hover:scale-105 active:scale-95",children:m.jsx(ni,{className:"w-4 h-4"})})]})})]})]},c.id)})})]})},_2=()=>{if(typeof window>"u"||!window.location)return"http://127.0.0.1:9999";const t=window.location.origin;return!t||t==="null"||t.startsWith("file:")||window.location.protocol==="file:"||window.location.port==="5173"||window.location.port==="5174"?"http://127.0.0.1:9999":t},u0=()=>{try{const t=window.AudioContext||window.webkitAudioContext;if(!t)return;const e=new t,n=e.currentTime,i=e.createOscillator(),r=e.createGain();i.type="sine",i.frequency.setValueAtTime(1046.5,n),i.frequency.exponentialRampToValueAtTime(1318.5,n+.15),r.gain.setValueAtTime(.25,n),r.gain.exponentialRampToValueAtTime(.001,n+.35),i.connect(r),r.connect(e.destination),i.start(n),i.stop(n+.35);const s=e.createOscillator(),a=e.createGain();s.type="sine",s.frequency.setValueAtTime(1567.98,n+.18),s.frequency.exponentialRampToValueAtTime(2093,n+.35),a.gain.setValueAtTime(.25,n+.18),a.gain.exponentialRampToValueAtTime(.001,n+.7),s.connect(a),a.connect(e.destination),s.start(n+.18),s.stop(n+.7)}catch{}};function y2(){const[t,e]=j.useState([]),n=j.useRef(new Set),i=j.useCallback(async()=>{try{const c=_2(),f=await(await fetch(`${c}/api/timers`)).json();if(f.success&&Array.isArray(f.timers)){const u=Date.now(),p=f.timers.map(g=>{const S=g.run_at?new Date(g.run_at).getTime():u,v=g.is_paused&&typeof g.remaining_seconds=="number"?g.remaining_seconds:Math.max(0,Math.round((S-u)/1e3));return{id:g.id,message:g.message||"Timer",total_seconds:g.total_seconds||v||60,remaining_seconds:v,run_at:g.run_at||new Date(u+v*1e3).toISOString(),created_at:g.created_at,timer_type:g.timer_type||"timer",is_expired:v===0,is_paused:!!g.is_paused}});e(p)}}catch(c){console.error("[useActiveTimers] Failed to load timers:",c)}},[]);j.useEffect(()=>{i()},[i]),j.useEffect(()=>{const c=h=>{const f=h.detail;if(!f)return;const{type:u,data:p}=f;if(u==="timer_created"){const g=Date.now(),S=p.run_at?new Date(p.run_at).getTime():g+(p.total_seconds||60)*1e3,v=Math.max(0,Math.round((S-g)/1e3)),d={id:p.id,message:p.message||"Timer",total_seconds:p.total_seconds||v||60,remaining_seconds:v,run_at:p.run_at||new Date(S).toISOString(),created_at:p.created_at,timer_type:p.timer_type||"timer",is_expired:!1,is_paused:!1};e(x=>[...x.filter(M=>M.id!==d.id),d])}else if(u==="timer_paused")p.id&&e(g=>g.map(S=>S.id===p.id?{...S,is_paused:!0,remaining_seconds:typeof p.remaining_seconds=="number"?p.remaining_seconds:S.remaining_seconds}:S));else if(u==="timer_resumed")p.id&&e(g=>g.map(S=>S.id===p.id?{...S,is_paused:!1,remaining_seconds:typeof p.remaining_seconds=="number"?p.remaining_seconds:S.remaining_seconds,run_at:p.run_at||new Date(Date.now()+(p.remaining_seconds||S.remaining_seconds)*1e3).toISOString()}:S));else if(u==="timer_cancelled")p.id?(e(g=>g.filter(S=>S.id!==p.id)),n.current.delete(p.id)):p.target==="all"&&(e([]),n.current.clear());else if(u==="timer_expired"||u==="reminder_alert"){const g=p.id;g&&!n.current.has(g)&&(n.current.add(g),u0()),e(S=>S.map(v=>v.id===g||p.message&&v.message===p.message?{...v,remaining_seconds:0,is_expired:!0,is_paused:!1}:v))}};return window.addEventListener("friday_timer_event",c),()=>{window.removeEventListener("friday_timer_event",c)}},[]),j.useEffect(()=>{if(t.length===0)return;const c=setInterval(()=>{const h=Date.now();e(f=>f.map(u=>{if(u.is_expired||u.is_paused)return u;const p=new Date(u.run_at).getTime(),g=Math.max(0,Math.round((p-h)/1e3));return g===0&&!u.is_expired?(n.current.has(u.id)||(n.current.add(u.id),u0()),{...u,remaining_seconds:0,is_expired:!0}):g!==u.remaining_seconds?{...u,remaining_seconds:g}:u}))},1e3);return()=>clearInterval(c)},[t.length]);const r=j.useCallback(async c=>{e(h=>h.filter(f=>f.id!==c)),n.current.delete(c);try{await yl(`/api/timers/${c}`)}catch(h){console.error("[useActiveTimers] Failed to delete timer on backend:",h)}},[]),s=j.useCallback(async c=>{e(h=>h.map(f=>f.id===c?{...f,is_paused:!0}:f));try{await en("/api/timers/pause",{job_id:c})}catch(h){console.error("[useActiveTimers] Failed to pause timer on backend:",h)}},[]),a=j.useCallback(async c=>{e(h=>h.map(f=>{if(f.id===c){const u=new Date(Date.now()+f.remaining_seconds*1e3).toISOString();return{...f,is_paused:!1,run_at:u}}return f}));try{await en("/api/timers/resume",{job_id:c})}catch(h){console.error("[useActiveTimers] Failed to resume timer on backend:",h)}},[]),o=j.useCallback(c=>{e(h=>h.filter(f=>f.id!==c)),n.current.delete(c),yl(`/api/timers/${c}`).catch(()=>{})},[]),l=j.useCallback(async c=>{const h=t.find(g=>g.id===c);if(!h)return;const f=h.remaining_seconds+60,u=h.total_seconds+60,p=new Date(Date.now()+f*1e3).toISOString();e(g=>g.map(S=>S.id===c?{...S,remaining_seconds:f,total_seconds:u,run_at:p,is_expired:!1}:S)),n.current.delete(c);try{await yl(`/api/timers/${c}`),await en("/api/timers",{message:h.message,seconds:f})}catch(g){console.error("[useActiveTimers] Failed to extend timer:",g)}},[t]);return{timers:t,cancelTimer:r,pauseTimer:s,resumeTimer:a,dismissTimer:o,addOneMinute:l,fetchActiveTimers:i}}const S2=()=>{var He;const t=typeof window<"u"&&!!((He=window.electronAPI)!=null&&He.setUiMode),[e,n]=j.useState(t?"capsule":"hud"),[i,r]=j.useState(null),s=Tu.useRef(null);s.current=i;const[a,o]=j.useState(!1),[l,c]=j.useState(!1),[h,f]=j.useState(!1),[u,p]=j.useState(null),[g,S]=j.useState(!1),[v,d]=j.useState(""),x=j.useRef(null),y=j.useRef(null),[M,E]=j.useState(""),[b,C]=j.useState({cpu:0,mem:0,battery:100}),[_,R]=j.useState(null),[L,T]=j.useState(null);j.useEffect(()=>{yi()},[]);const{currentModel:D,currentVoice:V,availableModels:G,setCurrentModel:k,setCurrentVoice:Z,selectModel:B,selectVoice:U,refreshModels:q}=l2(),ne=j.useCallback((ie,P)=>{k(ie),localStorage.setItem("friday_selected_model",ie),P&&localStorage.setItem("friday_selected_provider",P)},[k]),ce=j.useCallback(ie=>{Z(ie),localStorage.setItem("friday_selected_voice",ie)},[Z]),ue=j.useCallback(()=>{if(e==="capsule"){n("popup"),f(!0);return}f(ie=>!ie)},[e]),[Le,Ye]=j.useState(()=>{try{return localStorage.getItem("friday_voice_mode")==="true"}catch{return!1}}),Be=Tu.useRef({}),{state:Q,setState:se,messages:ae,setMessages:fe,isWsConnected:Ae,isSpeakingRef:ge,lastSpokenTextRef:qe,ttsCooldownTimerRef:Ve}=c2({isVoiceActive:Le,onModelSwitched:ne,onVoiceSwitched:ce,onTtsStarted:(ie,P)=>{var J,$;return($=(J=Be.current).onTtsStarted)==null?void 0:$.call(J,ie,P)},onTtsChunkStarted:(ie,P)=>{var J,$;return($=(J=Be.current).onTtsChunkStarted)==null?void 0:$.call(J,ie,P)},onTtsFinished:ie=>{var P,J;return(J=(P=Be.current).onTtsFinished)==null?void 0:J.call(P,ie)},onTtsCancelled:ie=>{var P,J;return(J=(P=Be.current).onTtsCancelled)==null?void 0:J.call(P,ie)},onWakeDetected:()=>{var ie,P;return(P=(ie=Be.current).onWakeDetected)==null?void 0:P.call(ie)}}),{timers:Xe,cancelTimer:K,pauseTimer:me,resumeTimer:he,dismissTimer:je,addOneMinute:Ee}=y2(),Ce=j.useCallback(async(ie,P=!1)=>{P||hf();const J=`user-${Date.now()}`,$=new Date().toLocaleTimeString();fe(oe=>[...oe,{id:J,role:"user",text:ie,timestamp:$}]),se("thinking");try{const oe=s.current;oe&&(r(null),s.current=null);const De=await en(oe?"/api/agent/region-ask":P?"/api/voice/process":"/api/command",oe?{query:ie||"What is this? Explain clearly.",region:oe,speak:!0}:{command:ie,text:ie,speak:!0});if(!De.ok)throw new Error(`Request failed (${De.status})`);const Te=await De.json();if(Te.action==="ignored_no_wake_word"){fe(et=>et.filter(Nn=>Nn.id!==J)),se("idle");return}if(Te.requires_confirmation&&Te.pending_confirmation){R({tool:Te.pending_confirmation.tool,arguments:Te.pending_confirmation.arguments,prompt:Te.pending_confirmation.prompt||Te.response||"Please confirm this action."}),se("idle"),ge.current=!1;return}const ut=Te.response||Te.text||"";if(ut){if(se("speaking"),ge.current=!0,qe.current=ut.toLowerCase().trim(),Sn.registerSpokenText(ut),fe(et=>et.length>0&&et[et.length-1].role==="assistant"&&et[et.length-1].text===ut?et:[...et,{id:`asst-${Date.now()}`,role:"assistant",text:ut,timestamp:new Date().toLocaleTimeString()}]),!Ae){clearTimeout(Ve.current);const et=Math.min(9e4,Math.max(8e3,ut.split(" ").length*600+4e3));Ve.current=setTimeout(()=>{ge.current=!1,se("idle")},et)}}else ge.current=!1,se("idle")}catch(oe){ge.current=!1,se("idle"),T(oe instanceof Error?oe.message:"Command failed. Is the FRIDAY backend running?"),console.error("Command dispatch error:",oe)}},[se,fe,ge,qe,Ve,Ae]),ze=j.useCallback(()=>{hf(),ge.current=!1,se(Le?"listening":"idle")},[se,ge,Le]),it=j.useCallback(async()=>{const ie=_;if(R(null),!!ie){se("thinking");try{const J=await(await en("/api/command/confirm",{tool:ie.tool,arguments:ie.arguments||{}})).json(),$=J.response||(J.success?"Done.":"Action failed.");fe(oe=>[...oe,{id:`asst-${Date.now()}`,role:"assistant",text:$,timestamp:new Date().toLocaleTimeString()}]),J.success||T($)}catch(P){T(P instanceof Error?P.message:"Confirmation failed.")}finally{se(Le?"listening":"idle")}}},[_,se,fe,Le]),I=j.useCallback(()=>{R(null),fe(ie=>[...ie,{id:`asst-${Date.now()}`,role:"assistant",text:"Okay, cancelled.",timestamp:new Date().toLocaleTimeString()}])},[fe]),It=j.useCallback(ie=>{let P=ie.trim();const J=P.toLowerCase();if(J.startsWith("hey friday")?P=P.substring(10).replace(/^[,\s]+/,"").trim():J.startsWith("hi friday")?P=P.substring(9).replace(/^[,\s]+/,"").trim():J.startsWith("friday")&&(P=P.substring(6).replace(/^[,\s]+/,"").trim()),_){const oe=(P||ie).toLowerCase().replace(/[.,!?]+/g," ").replace(/\s+/g," ").trim().replace(/^(yes|yeah|yep|yup|no|nope)(?:\s+\1)+$/i,"$1");if(["yes","confirm","proceed","do it","go ahead","ok","okay","sure","yeah","yup","yes please"].includes(oe)){it();return}if(["no","cancel","abort","nope","dont","don't","never mind","nevermind"].includes(oe)){I();return}}Ce(P||ie,!0)},[Ce,_,it,I]),rt=j.useCallback(ie=>{se(ie)},[se]),N=j.useCallback(ie=>{Ce(`click the "${ie}" button`,!1)},[Ce]),{voiceTranscript:w,audioLevel:O,toggleMicrophone:H,pttHold:ee,pttRelease:pe,onTtsStarted:xe,onTtsChunkStarted:te,onTtsFinished:re,onTtsCancelled:ve,onWakeDetected:Ie,setStandby:ye}=x2({isVoiceActive:Le,setIsVoiceActive:Ye,onVoiceCommand:It,isSpeakingRef:ge,lastSpokenTextRef:qe,onStateChange:rt});j.useEffect(()=>{if(typeof window>"u")return;document.body.classList.toggle("capsule-shell",t&&e!=="hud");const ie=window.electronAPI;ie!=null&&ie.setUiMode&&ie.setUiMode(e)},[e,t]),j.useEffect(()=>{_&&e==="capsule"&&n("popup")},[_,e]),j.useEffect(()=>{var ie,P;if(typeof window<"u"&&window.electronAPI){const J=window.electronAPI;J.toggleVoiceMode(()=>{H()}),(ie=J.onTogglePopup)==null||ie.call(J,()=>{n($=>$==="capsule"?"popup":"capsule")}),(P=J.onRegionSelected)==null||P.call(J,$=>{r($),n(oe=>oe==="capsule"?"popup":oe)})}},[H]),j.useEffect(()=>{const ie=P=>{const J=P.detail;J!=null&&J.content&&p(J)};return window.addEventListener("friday_clipboard_suggestion",ie),()=>window.removeEventListener("friday_clipboard_suggestion",ie)},[]),j.useEffect(()=>{const ie=P=>{var $,oe;const J=P.detail;typeof(J==null?void 0:J.standby)=="boolean"&&(S(J.standby),(oe=($=Be.current).setStandby)==null||oe.call($,J.standby))};return window.addEventListener("friday_voice_mode",ie),()=>window.removeEventListener("friday_voice_mode",ie)},[]),j.useEffect(()=>{var ie;e==="popup"&&((ie=x.current)==null||ie.scrollIntoView({behavior:"smooth"}))},[ae,e]),j.useEffect(()=>{const ie=ae[ae.length-1];if(!ie||ie.role!=="assistant"||!ie.text||ie.id===y.current)return;if(y.current=ie.id,e!=="capsule"){d("");return}d(ie.text.replace(/\s+/g," ").trim());const P=setTimeout(()=>d(""),6e3);return()=>clearTimeout(P)},[ae,e]),j.useEffect(()=>{Be.current={onTtsStarted:xe,onTtsChunkStarted:te,onTtsFinished:re,onTtsCancelled:ve,onWakeDetected:Ie,setStandby:ye}},[xe,te,re,ve,Ie,ye]),j.useEffect(()=>{let ie=!0;const P=Tn(),J=()=>{fetch(`${P}/api/telemetry`).then(oe=>oe.json()).then(oe=>{var Se;ie&&oe.telemetry&&C({cpu:Math.round(oe.telemetry.cpu_percent||0),mem:Math.round(oe.telemetry.memory_percent||0),battery:Math.round(((Se=oe.telemetry.battery)==null?void 0:Se.percent)||100)})}).catch(()=>{})};J();const $=setInterval(J,5e3);return()=>{ie=!1,clearInterval($)}},[]);const _e=ie=>{ie.preventDefault(),M.trim()&&(Ce(M.trim(),!1),E(""))},Fe=async ie=>{ie==="crawl"?await Ce("Crawl and summarize top 5 tech articles from https://news.ycombinator.com"):ie==="weather"?await Ce("What is the current weather forecast?"):ie==="health"?await Ce("Run system diagnostics and report CPU, memory, and disk health."):ie==="downloads"?await Ce("List the latest 5 downloaded files in my Downloads directory."):ie==="timer"&&await Ce("Set a 1 minute timer for quick focus.")};if(e!=="hud"){const ie=ae.slice(-16);return m.jsxs("div",{className:`w-screen h-screen flex flex-col items-center ${e==="capsule"?"justify-center":"justify-end p-2"} bg-transparent select-none overflow-hidden font-sans`,children:[e==="popup"&&m.jsxs("div",{className:"friday-glass-popup friday-popup-in w-[424px] flex-1 min-h-0 mb-2.5 rounded-2xl border border-cyan-400/25 flex flex-col overflow-hidden",children:[m.jsxs("div",{className:"app-drag flex items-center justify-between px-3.5 py-2.5 border-b border-slate-800/80 bg-slate-900/50",children:[m.jsxs("div",{className:"flex items-center gap-2",children:[m.jsx("span",{className:"text-xs font-mono font-bold tracking-wider text-cyan-400",children:"FRIDAY"}),m.jsxs("span",{className:"text-[10px] font-mono text-slate-400",children:["CPU ",b.cpu,"% · RAM ",b.mem,"%"]})]}),m.jsxs("div",{className:"app-no-drag flex items-center gap-1.5",children:[m.jsx(pf,{currentModel:D,availableModels:G,onSelectModel:B,onRefreshModels:q}),m.jsx("button",{type:"button",onClick:()=>c(!0),title:"Daily Assistant & Health Settings",className:"p-1.5 rounded-lg text-slate-400 hover:text-cyan-300 hover:bg-slate-800/80 transition-colors",children:m.jsx(XT,{className:"w-3.5 h-3.5"})}),m.jsx("button",{type:"button",onClick:()=>n("capsule"),title:"Collapse to Capsule",className:"p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/80 transition-colors",children:m.jsx(Jm,{className:"w-3.5 h-3.5"})})]})]}),m.jsxs("div",{className:"flex items-center gap-1.5 px-3.5 py-1.5 border-b border-slate-800/60 bg-slate-900/25 overflow-x-auto",children:[m.jsx("span",{className:"text-[10px] font-mono text-slate-500 shrink-0",children:"Presets:"}),["coding","research","focus"].map(P=>m.jsx("button",{type:"button",onClick:()=>Ce(`arrange workspace ${P}`,!1),className:"px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/40 transition-colors capitalize shrink-0",children:P},P)),m.jsx("button",{type:"button",onClick:async()=>{try{const J=await(await fetch(`${Tn()}/api/briefing`)).json();J!=null&&J.text&&fe($=>[...$,{id:`brief-${Date.now()}`,role:"assistant",text:J.text,timestamp:new Date().toLocaleTimeString()}])}catch{}},className:"px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-emerald-300 hover:border-emerald-500/40 transition-colors shrink-0",children:"Brief"}),m.jsx("button",{type:"button",onClick:()=>Ce("list my projects",!1),className:"px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-cyan-400/90 hover:text-cyan-300 hover:border-cyan-500/40 transition-colors shrink-0",children:"D:\\Projects"})]}),Xe.length>0&&m.jsx("div",{className:"px-3 pt-2",children:m.jsx(c0,{timers:Xe,onCancel:K,onPause:me,onResume:he,onDismiss:je,onAddOneMinute:Ee})}),m.jsxs("div",{className:"flex-1 min-h-0 overflow-y-auto px-3.5 py-3 space-y-2.5",children:[ie.map(P=>m.jsx("div",{className:`friday-msg-in flex flex-col ${P.role==="user"?"items-end":"items-start"}`,children:m.jsx("div",{className:`max-w-[88%] px-3 py-2 rounded-xl text-xs leading-relaxed whitespace-pre-wrap break-words ${P.role==="user"?"bg-cyan-500/15 border border-cyan-500/30 text-cyan-50":"bg-slate-900/90 border border-slate-800 text-slate-200"}`,children:P.text})},P.id)),m.jsx("div",{ref:x})]}),u&&m.jsxs("div",{className:"flex items-center justify-between gap-2 px-3 py-1.5 border-t border-amber-500/30 bg-amber-950/30 text-[11px] text-amber-100",children:[m.jsxs("span",{className:"truncate font-mono",children:["Copied ",u.category.replace("_"," "),": ",u.preview]}),m.jsxs("div",{className:"flex items-center gap-1.5 shrink-0",children:[m.jsx("button",{type:"button",onClick:()=>{const P=u.content;p(null),Ce(`Explain and help with this copied ${u.category.replace("_"," ")}:
${P}`,!1)},className:"px-2 py-0.5 rounded-md bg-amber-500/20 border border-amber-400/40 hover:bg-amber-500/30 text-amber-100",children:"Ask"}),m.jsx("button",{type:"button",onClick:()=>p(null),className:"p-0.5 text-slate-400 hover:text-white",title:"Dismiss",children:m.jsx(ni,{className:"w-3.5 h-3.5"})})]})]}),i&&m.jsxs("div",{className:"flex items-center justify-between gap-2 px-3 py-1.5 border-t border-cyan-500/30 bg-cyan-950/35 text-[11px] text-cyan-200",children:[m.jsxs("span",{className:"truncate font-mono",children:["Region selected: ",i.width,"×",i.height]}),m.jsxs("div",{className:"flex items-center gap-1.5 shrink-0",children:[m.jsx("button",{type:"button",onClick:()=>Ce("What is this? Explain clearly.",!1),className:"px-2 py-0.5 rounded-md bg-cyan-500/20 border border-cyan-400/40 hover:bg-cyan-500/30 text-cyan-100",children:"Explain"}),m.jsx("button",{type:"button",onClick:()=>r(null),className:"p-0.5 text-slate-400 hover:text-white",title:"Clear region",children:m.jsx(ni,{className:"w-3.5 h-3.5"})})]})]}),m.jsxs("form",{onSubmit:_e,className:"flex items-center gap-2 px-3 py-2.5 border-t border-slate-800/80 bg-slate-900/40",children:[t&&m.jsx("button",{type:"button",onClick:()=>{var P,J;return(J=(P=window.electronAPI)==null?void 0:P.startRegionSnip)==null?void 0:J.call(P)},className:"p-2 rounded-xl bg-slate-900/90 border border-slate-800 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors",title:"Region-to-Ask (Ctrl+Alt+A)",children:m.jsx(UT,{className:"w-3.5 h-3.5"})}),m.jsx("input",{type:"text",value:M,onChange:P=>E(P.target.value),placeholder:i?"Ask about this region...":"Ask FRIDAY...",className:"flex-1 bg-slate-900/90 border border-slate-800 focus:border-cyan-500/60 rounded-xl px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"}),m.jsx("button",{type:"submit",disabled:!M.trim()&&!i,className:"p-2 rounded-xl bg-cyan-500/20 border border-cyan-500/40 text-cyan-300 hover:bg-cyan-500/30 disabled:opacity-40 transition-colors",title:"Send",children:m.jsx(fv,{className:"w-3.5 h-3.5"})})]})]}),e==="popup"&&h&&m.jsx("div",{className:"relative w-[424px] flex justify-end pr-2 z-50",children:m.jsx(mv,{currentVoice:V,onSelectVoice:ce,defaultOpen:!0,placement:"up",hideTrigger:!0,onClose:()=>f(!1)})}),m.jsx(e2,{state:Q,isVoiceActive:Le,isStandby:g,audioLevel:O,transcript:w,latestReply:v,isPopupOpen:e==="popup",currentVoice:V,isVoicePickerOpen:h,onToggleVoicePicker:ue,onToggleMic:H,onPttHold:ee,onPttRelease:pe,onStop:ze,onTogglePopup:()=>n(P=>P==="capsule"?"popup":"capsule"),onOpenHud:()=>n("hud")}),m.jsx(r0,{pending:_,onConfirm:it,onCancel:I}),m.jsx(s0,{message:L,onDismiss:()=>T(null)}),m.jsx(v2,{isOpen:l,onClose:()=>c(!1),onRunBriefing:async()=>{try{const J=await(await fetch(`${Tn()}/api/briefing`)).json();J!=null&&J.text&&(n($=>$==="capsule"?"popup":$),fe($=>[...$,{id:`brief-${Date.now()}`,role:"assistant",text:J.text,timestamp:new Date().toLocaleTimeString()}]))}catch{}}}),m.jsx(a0,{onAutopilotClick:N})]})}return m.jsxs("div",{className:"min-h-screen w-full flex flex-col items-center justify-between p-4 sm:p-6 bg-slate-950/95 relative select-none overflow-hidden font-sans",children:[m.jsx(bT,{state:Q,onClick:()=>o(!a)}),m.jsxs("div",{className:"fixed top-4 left-4 right-4 flex items-center justify-between z-30 pointer-events-auto",children:[m.jsxs("div",{className:"flex items-center gap-2.5",children:[m.jsxs("div",{className:"flex items-center gap-2 px-3.5 py-1.5 rounded-full glass-panel border border-cyan-500/30 text-[11px] font-mono shadow-2xl backdrop-blur-md",children:[m.jsx("span",{className:`w-2 h-2 rounded-full ${Ae?"bg-cyan-400 animate-pulse glow-cyan":"bg-rose-500"}`}),m.jsx("span",{className:"text-slate-200 font-bold tracking-wider",children:Ae?"FRIDAY // v2.1":"DISCONNECTED"})]}),m.jsxs("button",{onClick:H,className:`flex items-center gap-2 px-3.5 py-1.5 rounded-full border text-[11px] font-mono transition-all shadow-2xl backdrop-blur-md ${Le?"bg-rose-950/80 border-rose-500 text-rose-300 shadow-rose-500/30 animate-pulse":"glass-panel border-slate-800 text-slate-400 hover:text-white hover:border-slate-700"}`,children:[Le?m.jsx(Zl,{className:"w-3.5 h-3.5 text-rose-400"}):m.jsx(uv,{className:"w-3.5 h-3.5"}),m.jsx("span",{children:Le?'VOICE LISTENING ("Friday")':"MIC OFF"})]}),m.jsxs("div",{className:"hidden lg:flex items-center gap-3 px-3.5 py-1.5 rounded-full glass-panel border border-slate-800 text-[11px] font-mono text-slate-400 backdrop-blur-md",children:[m.jsxs("div",{className:"flex items-center gap-1",children:[m.jsx(Ah,{className:"w-3 h-3 text-cyan-400"}),m.jsxs("span",{children:["CPU: ",m.jsxs("strong",{className:"text-slate-200",children:[b.cpu,"%"]})]})]}),m.jsxs("div",{className:"flex items-center gap-1",children:[m.jsx(Eh,{className:"w-3 h-3 text-emerald-400"}),m.jsxs("span",{children:["RAM: ",m.jsxs("strong",{className:"text-slate-200",children:[b.mem,"%"]})]})]})]})]}),m.jsxs("div",{className:"flex items-center gap-2",children:[t&&m.jsxs("button",{type:"button",onClick:()=>n("capsule"),title:"Collapse to Floating Capsule",className:"flex items-center gap-1.5 px-3 py-1.5 rounded-full glass-panel border border-cyan-500/30 text-[11px] font-mono text-cyan-300 hover:bg-cyan-500/15 transition-colors",children:[m.jsx(Jm,{className:"w-3.5 h-3.5"}),m.jsx("span",{children:"Capsule"})]}),m.jsx(pf,{currentModel:D,availableModels:G,onSelectModel:B,onRefreshModels:q})]})]}),m.jsx("div",{className:"flex-1 flex flex-col items-center justify-center z-10 pointer-events-none mt-12 max-w-xl w-full px-4",children:w&&Le&&m.jsxs("div",{className:"mb-4 px-6 py-3 rounded-2xl glass-panel-glow border border-cyan-400/40 text-xs font-mono text-cyan-200 max-w-lg text-center shadow-2xl backdrop-blur-xl animate-in fade-in zoom-in duration-200 flex items-center gap-2",children:[m.jsx("span",{className:"w-2 h-2 rounded-full bg-cyan-400 animate-ping"}),m.jsxs("span",{className:"italic",children:['"',w,'"']})]})}),m.jsxs("div",{className:"flex flex-col items-center z-20 pointer-events-auto pb-3 gap-3 w-full max-w-3xl px-4",children:[m.jsx(c0,{timers:Xe,onCancel:K,onPause:me,onResume:he,onDismiss:je,onAddOneMinute:Ee}),m.jsxs("form",{onSubmit:_e,className:"w-full flex items-center gap-2 p-1.5 pl-4 rounded-2xl glass-panel-glow border border-cyan-500/30 shadow-2xl backdrop-blur-2xl transition-all focus-within:border-cyan-400 focus-within:shadow-cyan-500/20",children:[m.jsx("input",{type:"text",value:M,onChange:ie=>E(ie.target.value),placeholder:'Ask Friday, execute command, or say "Friday"...',className:"flex-1 bg-transparent border-none text-xs sm:text-sm text-slate-100 placeholder-slate-500 focus:outline-none font-sans"}),m.jsx("button",{type:"button",onClick:H,onMouseDown:()=>ee(),onMouseUp:()=>pe(),onTouchStart:()=>ee(),onTouchEnd:()=>pe(),title:Le?"Mute Voice (or hold to Push-to-Talk)":"Activate Voice Mode (or hold to Push-to-Talk)",className:`p-2 rounded-xl border transition-all ${Le?"bg-rose-500/20 border-rose-500 text-rose-400 animate-pulse":"bg-slate-900 border-slate-800 text-slate-400 hover:text-white"}`,children:m.jsx(Zl,{className:"w-4 h-4"})}),m.jsx("button",{type:"submit",disabled:!M.trim(),className:"px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-mono text-xs font-bold transition-all shadow-lg shadow-cyan-500/25 hover:scale-105 active:scale-95 disabled:opacity-40 disabled:pointer-events-none",children:"SEND"}),(Q==="thinking"||Q==="speaking")&&m.jsxs("button",{type:"button",onClick:ze,title:"Stop / Cancel","aria-label":"Stop or cancel the current action",className:"flex items-center gap-1.5 px-3 py-2 rounded-xl bg-rose-500/90 hover:bg-rose-400 text-white font-mono text-xs font-bold transition-all shadow-lg shadow-rose-500/25 active:scale-95",children:[m.jsx(hv,{className:"w-3.5 h-3.5"}),"STOP"]})]}),m.jsx(o2,{onAction:Fe}),m.jsxs("button",{onClick:()=>o(!a),className:"flex items-center gap-2 px-5 py-1.5 rounded-xl glass-panel border border-cyan-500/20 text-[11px] font-mono text-cyan-300 hover:bg-slate-900/90 transition-all hover:scale-105 shadow-2xl backdrop-blur-md",children:[m.jsx(HT,{className:"w-3.5 h-3.5"}),m.jsx("span",{children:a?"Close Telemetry":`Telemetry & Workspace (${ae.length})`})]})]}),m.jsx(a2,{isOpen:a,onClose:()=>o(!1),messages:ae,onSendMessage:ie=>Ce(ie,!1),isListening:Le,onToggleMic:H,currentModel:D,onModelChange:B,currentVoice:V,onVoiceChange:U,availableModels:G}),m.jsx(r0,{pending:_,onConfirm:it,onCancel:I}),m.jsx(s0,{message:L,onDismiss:()=>T(null)}),m.jsx(a0,{onAutopilotClick:N})]})};Au.createRoot(document.getElementById("root")).render(m.jsx(Tu.StrictMode,{children:m.jsx(S2,{})}));
