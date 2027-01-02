var h=globalThis,g=h.ShadowRoot&&(h.ShadyCSS===void 0||h.ShadyCSS.nativeShadow)&&`adoptedStyleSheets`in Document.prototype&&`replace`in CSSStyleSheet.prototype,v=Symbol(),w=new WeakMap,i=class{constructor(e,t,n){if(this._$cssResult$=!0,n!==v)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,t=this.t;if(g&&e===void 0){let n=t!==void 0&&t.length===1;n&&(e=w.get(t)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),n&&w.set(t,e))}return e}toString(){return this.cssText}},a=e=>new i(typeof e==`string`?e:e+``,void 0,v),o=(e,...t)=>new i(e.length===1?e[0]:t.reduce((t,n,r)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if(typeof e==`number`)return e;throw Error(`Value passed to 'css' function must be a 'css' function result: `+e+`. Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.`)})(n)+e[r+1],e[0]),e,v),s=(e,t)=>{if(g)e.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let n of t){let t=document.createElement(`style`),r=h.litNonce;r!==void 0&&t.setAttribute(`nonce`,r),t.textContent=n.cssText,e.appendChild(t)}},c=g?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t=``;for(let n of e.cssRules)t+=n.cssText;return a(t)})(e):e,{is:l,defineProperty:u,getOwnPropertyDescriptor:d,getOwnPropertyNames:f,getOwnPropertySymbols:p,getPrototypeOf:m}=Object,e=globalThis,t=e.trustedTypes,_=t?t.emptyScript:``,n=e.reactiveElementPolyfillSupport,y=(e,t)=>e,b={toAttribute(e,t){switch(t){case Boolean:e=e?_:null;break;case Object:case Array:e=e==null?e:JSON.stringify(e)}return e},fromAttribute(e,t){let n=e;switch(t){case Boolean:n=e!==null;break;case Number:n=e===null?null:Number(e);break;case Object:case Array:try{n=JSON.parse(e)}catch{n=null}}return n}},x=(e,t)=>!l(e,t),S={attribute:!0,type:String,converter:b,reflect:!1,useDefault:!1,hasChanged:x};Symbol.metadata??=Symbol(`metadata`),e.litPropertyMetadata??=new WeakMap;var C=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=S){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let n=Symbol(),r=this.getPropertyDescriptor(e,n,t);r!==void 0&&u(this.prototype,e,r)}}static getPropertyDescriptor(e,t,n){let{get:r,set:i}=d(this.prototype,e)??{get(){return this[t]},set(e){this[t]=e}};return{get:r,set(t){let a=r?.call(this);i?.call(this,t),this.requestUpdate(e,a,n)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??S}static _$Ei(){if(this.hasOwnProperty(y(`elementProperties`)))return;let e=m(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(y(`finalized`)))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(y(`properties`))){let e=this.properties,t=[...f(e),...p(e)];for(let n of t)this.createProperty(n,e[n])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[e,n]of t)this.elementProperties.set(e,n)}this._$Eh=new Map;for(let[e,t]of this.elementProperties){let n=this._$Eu(e,t);n!==void 0&&this._$Eh.set(n,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let n=new Set(e.flat(1/0).reverse());for(let e of n)t.unshift(c(e))}else e!==void 0&&t.push(c(e));return t}static _$Eu(e,t){let n=t.attribute;return!1===n?void 0:typeof n==`string`?n:typeof e==`string`?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=new Map,t=this.constructor.elementProperties;for(let n of t.keys())this.hasOwnProperty(n)&&(e.set(n,this[n]),delete this[n]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return s(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,n){this._$AK(e,n)}_$ET(e,t){let n=this.constructor.elementProperties.get(e),r=this.constructor._$Eu(e,n);if(r!==void 0&&!0===n.reflect){let i=(n.converter?.toAttribute===void 0?b:n.converter).toAttribute(t,n.type);this._$Em=e,i==null?this.removeAttribute(r):this.setAttribute(r,i),this._$Em=null}}_$AK(e,t){let n=this.constructor,r=n._$Eh.get(e);if(r!==void 0&&this._$Em!==r){let e=n.getPropertyOptions(r),i=typeof e.converter==`function`?{fromAttribute:e.converter}:e.converter?.fromAttribute===void 0?b:e.converter;this._$Em=r;let a=i.fromAttribute(t,e.type);this[r]=a??this._$Ej?.get(r)??a,this._$Em=null}}requestUpdate(e,t,n,r=!1,i){if(e!==void 0){let a=this.constructor;if(!1===r&&(i=this[e]),n??=a.getPropertyOptions(e),!((n.hasChanged??x)(i,t)||n.useDefault&&n.reflect&&i===this._$Ej?.get(e)&&!this.hasAttribute(a._$Eu(e,n))))return;this.C(e,t,n)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:n,reflect:r,wrapped:i},a){n&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,a??t??this[e]),!0!==i||a!==void 0)||(this._$AL.has(e)||(this.hasUpdated||n||(t=void 0),this._$AL.set(e,t)),!0===r&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}let e=this.constructor.elementProperties;if(e.size>0)for(let[t,n]of e){let{wrapped:e}=n,r=this[t];!0!==e||this._$AL.has(t)||r===void 0||this.C(t,void 0,n,r)}}let e=!1,t=this._$AL;try{(e=this.shouldUpdate(t))?(this.willUpdate(t),this._$EO?.forEach(e=>e.hostUpdate?.()),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(e){}firstUpdated(e){}};C.elementStyles=[],C.shadowRootOptions={mode:`open`},C[y(`elementProperties`)]=new Map,C[y(`finalized`)]=new Map,n?.({ReactiveElement:C}),(e.reactiveElementVersions??=[]).push(`2.1.2`);var r=globalThis,T=e=>e,E=r.trustedTypes,D=E?E.createPolicy(`lit-html`,{createHTML:e=>e}):void 0,O=`$lit$`,k=`lit$${Math.random().toFixed(9).slice(2)}$`,A=`?`+k,ee=`<${A}>`,j=document,M=()=>j.createComment(``),N=e=>e===null||typeof e!=`object`&&typeof e!=`function`,te=Array.isArray,P="[ \t\n\f\r]",F=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,ne=/-->/g,I=/>/g,L=RegExp(`>|${P}(?:([^\\s"'>=/]+)(${P}*=${P}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,`g`),re=/'/g,ie=/"/g,ae=/^(?:script|style|textarea|title)$/i,R=(e=>(t,...n)=>({_$litType$:e,strings:t,values:n}))(1),z=Symbol.for(`lit-noChange`),B=Symbol.for(`lit-nothing`),oe=new WeakMap,V=j.createTreeWalker(j,129);function H(e,t){if(!te(e)||!e.hasOwnProperty(`raw`))throw Error(`invalid template strings array`);return D===void 0?t:D.createHTML(t)}var U=(e,t)=>{let n=e.length-1,r=[],i,a=t===2?`<svg>`:t===3?`<math>`:``,o=F;for(let t=0;t<n;t++){let n=e[t],s,c,l=-1,u=0;for(;u<n.length&&(o.lastIndex=u,(c=o.exec(n))!==null);)u=o.lastIndex,o===F?c[1]===`!--`?o=ne:c[1]===void 0?c[2]===void 0?c[3]!==void 0&&(o=L):(ae.test(c[2])&&(i=RegExp(`</`+c[2],`g`)),o=L):o=I:o===L?c[0]===`>`?(o=i??F,l=-1):c[1]===void 0?l=-2:(l=o.lastIndex-c[2].length,s=c[1],o=c[3]===void 0?L:c[3]===`"`?ie:re):o===ie||o===re?o=L:o===ne||o===I?o=F:(o=L,i=void 0);let d=o===L&&e[t+1].startsWith(`/>`)?` `:``;a+=o===F?n+ee:l>=0?(r.push(s),n.slice(0,l)+O+n.slice(l)+k+d):n+k+(l===-2?t:d)}return[H(e,a+(e[n]||`<?>`)+(t===2?`</svg>`:t===3?`</math>`:``)),r]},se=class e{constructor({strings:t,_$litType$:n},r){let i;this.parts=[];let a=0,o=0,s=t.length-1,c=this.parts,[l,u]=U(t,n);if(this.el=e.createElement(l,r),V.currentNode=this.el.content,n===2||n===3){let e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;(i=V.nextNode())!==null&&c.length<s;){if(i.nodeType===1){if(i.hasAttributes())for(let e of i.getAttributeNames())if(e.endsWith(O)){let t=u[o++],n=i.getAttribute(e).split(k),r=/([.?@])?(.*)/.exec(t);c.push({type:1,index:a,name:r[2],strings:n,ctor:r[1]===`.`?de:r[1]===`?`?et:r[1]===`@`?tt:ue}),i.removeAttribute(e)}else e.startsWith(k)&&(c.push({type:6,index:a}),i.removeAttribute(e));if(ae.test(i.tagName)){let e=i.textContent.split(k),t=e.length-1;if(t>0){i.textContent=E?E.emptyScript:``;for(let n=0;n<t;n++)i.append(e[n],M()),V.nextNode(),c.push({type:2,index:++a});i.append(e[t],M())}}}else if(i.nodeType===8){if(i.data===A)c.push({type:2,index:a});else{let e=-1;for(;(e=i.data.indexOf(k,e+1))!==-1;)c.push({type:7,index:a}),e+=k.length-1}}a++}}static createElement(e,t){let n=j.createElement(`template`);return n.innerHTML=e,n}};function W(e,t,n=e,r){if(t===z)return t;let i=r===void 0?n._$Cl:n._$Co?.[r],a=N(t)?void 0:t._$litDirective$;return i?.constructor!==a&&(i?._$AO?.(!1),a===void 0?i=void 0:(i=new a(e))._$AT(e,n,r),r===void 0?n._$Cl=i:(n._$Co??=[])[r]=i),i!==void 0&&(t=W(e,i._$AS(e,t.values),i,r)),t}var ce=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:n}=this._$AD,r=(e?.creationScope??j).importNode(t,!0);V.currentNode=r;let i=V.nextNode(),a=0,o=0,s=n[0];for(;s!==void 0;){if(a===s.index){let t;s.type===2?t=new le(i,i.nextSibling,this,e):s.type===1?t=new s.ctor(i,s.name,s.strings,this,e):s.type===6&&(t=new nt(i,this,e)),this._$AV.push(t),s=n[++o]}a!==s?.index&&(i=V.nextNode(),a++)}return V.currentNode=j,r}p(e){let t=0;for(let n of this._$AV)n!==void 0&&(n.strings===void 0?n._$AI(e[t]):(n._$AI(e,n,t),t+=n.strings.length-2)),t++}},le=class e{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,n,r){this.type=2,this._$AH=B,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=n,this.options=r,this._$Cv=r?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=W(this,e,t),N(e)?e===B||e==null||e===``?(this._$AH!==B&&this._$AR(),this._$AH=B):e!==this._$AH&&e!==z&&this._(e):e._$litType$===void 0?e.nodeType===void 0?(e=>te(e)||typeof e?.[Symbol.iterator]==`function`)(e)?this.k(e):this._(e):this.T(e):this.$(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==B&&N(this._$AH)?this._$AA.nextSibling.data=e:this.T(j.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:n}=e,r=typeof n==`number`?this._$AC(e):(n.el===void 0&&(n.el=se.createElement(H(n.h,n.h[0]),this.options)),n);if(this._$AH?._$AD===r)this._$AH.p(t);else{let e=new ce(r,this),n=e.u(this.options);e.p(t),this.T(n),this._$AH=e}}_$AC(e){let t=oe.get(e.strings);return t===void 0&&oe.set(e.strings,t=new se(e)),t}k(t){te(this._$AH)||(this._$AH=[],this._$AR());let n=this._$AH,r,i=0;for(let a of t)i===n.length?n.push(r=new e(this.O(M()),this.O(M()),this,this.options)):r=n[i],r._$AI(a),i++;i<n.length&&(this._$AR(r&&r._$AB.nextSibling,i),n.length=i)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){let t=T(e).nextSibling;T(e).remove(),e=t}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},ue=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,n,r,i){this.type=1,this._$AH=B,this._$AN=void 0,this.element=e,this.name=t,this._$AM=r,this.options=i,n.length>2||n[0]!==``||n[1]!==``?(this._$AH=Array(n.length-1).fill(new String),this.strings=n):this._$AH=B}_$AI(e,t=this,n,r){let i=this.strings,a=!1;if(i===void 0)e=W(this,e,t,0),(a=!N(e)||e!==this._$AH&&e!==z)&&(this._$AH=e);else{let r=e,o,s;for(e=i[0],o=0;o<i.length-1;o++)(s=W(this,r[n+o],t,o))===z&&(s=this._$AH[o]),a||=!N(s)||s!==this._$AH[o],s===B?e=B:e!==B&&(e+=(s??``)+i[o+1]),this._$AH[o]=s}a&&!r&&this.j(e)}j(e){e===B?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??``)}},de=class extends ue{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===B?void 0:e}},et=class extends ue{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==B)}},tt=class extends ue{constructor(e,t,n,r,i){super(e,t,n,r,i),this.type=5}_$AI(e,t=this){if((e=W(this,e,t,0)??B)===z)return;let n=this._$AH,r=e===B&&n!==B||e.capture!==n.capture||e.once!==n.once||e.passive!==n.passive,i=e!==B&&(n===B||r);r&&this.element.removeEventListener(this.name,this,n),i&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH==`function`?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},nt=class{constructor(e,t,n){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=n}get _$AU(){return this._$AM._$AU}_$AI(e){W(this,e)}};(0,r.litHtmlPolyfillSupport)?.(se,le),(r.litHtmlVersions??=[]).push(`3.3.3`);var rt=(e,t,n)=>{let r=n?.renderBefore??t,i=r._$litPart$;if(i===void 0){let e=n?.renderBefore??null;r._$litPart$=i=new le(t.insertBefore(M(),e),e,void 0,n??{})}return i._$AI(e),i},it=globalThis,G=class extends C{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=rt(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return z}};G._$litElement$=!0,G.finalized=!0,it.litElementHydrateSupport?.({LitElement:G}),(0,it.litElementPolyfillSupport)?.({LitElement:G}),(it.litElementVersions??=[]).push(`4.2.2`);var at=`unraid-management-agent-server-card-editor`,ot=`unraid-management-agent-storage-card-editor`,st=`unraid-management-agent-docker-card-editor`,ct=`unraid-management-agent-ups-card-editor`,lt=`unraid-management-agent-vm-card-editor`,ut=`unraid-management-agent-shares-card-editor`,dt=`unraid-management-agent-network-card-editor`,en=`unraid-management-agent-zfs-card-editor`,tn=`unraid-management-agent-fans-card-editor`,nn=`unraid-management-agent-gpu-card-editor`,rn=`unraid-management-agent-notifications-card-editor`,an=`unraid-management-agent-maintenance-card-editor`,on=`unraid-management-agent-remote-shares-card-editor`,sn=`unraid-management-agent-unassigned-devices-card-editor`,cn=`unraid-management-agent-dashboard-card-editor`,ln=[o`
  :host {
    --unraid-primary: var(
      --primary-color,
      var(--ha-color-fill-primary-loud-resting, #03a9f4)
    );
    --unraid-accent: var(--unraid-primary);
    --unraid-online: var(
      --success-color,
      var(--ha-color-fill-success-loud-resting, #00883c)
    );
    --unraid-warning: var(
      --warning-color,
      var(--ha-color-fill-warning-loud-resting, #c94e00)
    );
    --unraid-error: var(
      --error-color,
      var(--ha-color-fill-danger-loud-resting, #db4437)
    );
    --unraid-standby: var(
      --disabled-text-color,
      var(--ha-color-text-disabled, #7a7a7a)
    );
    /* HA has no semantic info token; fall back to the primary accent. */
    --unraid-info: var(--info-color, var(--unraid-primary));
    --unraid-card-bg: var(
      --ha-card-background,
      var(--card-background-color, var(--ha-color-surface-default, #ffffff))
    );
    --unraid-border: var(
      --ha-card-border-color,
      var(--divider-color, var(--ha-color-border-neutral-quiet, #e0e0e0))
    );
    --unraid-radius: var(--ha-card-border-radius, var(--ha-border-radius-lg, 12px));
    --unraid-text: var(--primary-text-color, var(--ha-color-text-primary, #212121));
    --unraid-subtext: var(
      --secondary-text-color,
      var(--ha-color-text-secondary, #5e5e5e)
    );
    --unraid-on-primary: var(
      --text-primary-color,
      var(--ha-color-on-primary-loud, #ffffff)
    );
    --unraid-focus: var(--ha-color-focus, var(--unraid-text));
  }
`,o`
    :host {
      display: block;
      box-sizing: border-box;
      font-family: var(--ha-font-family-body, inherit);
      font-size: var(--ha-font-size-m, 14px);
    }

    *,
    *::before,
    *::after {
      box-sizing: border-box;
    }

    button,
    input,
    select {
      font: inherit;
    }

    /* Controls that replaced clickable rows and gauges. Zero specificity, so
       each element's own class still sets its look. */
    :where(.interactive) {
      appearance: none;
      inline-size: 100%;
      min-block-size: 40px;
      padding: 0;
      border: none;
      background: transparent;
      color: inherit;
      text-align: start;
      cursor: pointer;
      touch-action: manipulation;
    }

    :where(.interactive:disabled) {
      color: inherit;
      cursor: default;
    }

    :where(.interactive [data-block]) {
      display: block;
      min-width: 0;
    }

    .sr-only {
      position: absolute;
      inline-size: 1px;
      block-size: 1px;
      overflow: hidden;
      clip-path: inset(50%);
      white-space: nowrap;
    }

    ha-card {
      box-sizing: border-box;
      padding: var(--ha-space-4, 16px);
      background: var(--unraid-card-bg);
      border: var(--ha-card-border-width, 1px) solid var(--unraid-border);
      border-radius: var(--unraid-radius);
      box-shadow: var(--ha-card-box-shadow, none);
      backdrop-filter: var(--ha-card-backdrop-filter, none);
      color: var(--unraid-text);
    }

    /* Keep containment inside the card so Sections can size the host normally. */
    .uma-card-content {
      container: unraid-card / inline-size;
      display: flex;
      flex-direction: column;
      gap: var(--ha-space-3, 12px);
      min-inline-size: 0;
    }

    .ltr-value {
      direction: ltr;
      unicode-bidi: isolate;
    }

    .vm-labels {
      display: flex;
      flex-direction: column;
      min-inline-size: 0;
    }

    .entity-name {
      min-inline-size: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-weight: var(--ha-font-weight-bold, 700);
      font-size: var(--ha-font-size-m, 14px);
    }

    .gpu-header, .gpu-name {
      display: flex;
      align-items: center;
      gap: var(--ha-space-2, 8px);
      min-inline-size: 0;
    }

    .gpu-header {
      justify-content: space-between;
      margin-block-end: var(--ha-space-2, 8px);
      inline-size: 100%;
    }

    .gpu-name { flex: 1; }
    .badge.gpu-driver { white-space: normal; overflow-wrap: anywhere; }

    :host([embedded]) ha-card {
      border: none;
      box-shadow: none;
      backdrop-filter: none;
      background: transparent;
      padding: 0;
    }

    .icon {
      display: inline-block;
      vertical-align: middle;
      fill: currentColor;
      flex-shrink: 0;
    }

    /* Header */
    .header {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: var(--ha-space-2, 8px);
    }

    .header-main {
      display: flex;
      flex: 1 1 auto;
      align-items: center;
      gap: var(--ha-space-3, 12px);
      min-width: 0;
    }

    .header-icon {
      width: 40px;
      height: 40px;
      border-radius: var(--ha-border-radius-lg, 12px);
      background: color-mix(in srgb, var(--unraid-accent) 15%, transparent);
      color: var(--unraid-accent);
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }

    .header-titles {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }

    .header-title {
      /* Compact density: --ha-font-size-l, not the 24px --ha-card-header-font-size. */
      font-size: var(--ha-font-size-l, 16px);
      font-family: var(--ha-card-header-font-family, inherit);
      font-weight: var(--ha-font-weight-bold, 700);
      color: var(--ha-card-header-color, var(--unraid-text));
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      line-height: 1.25;
    }

    .header-subtitle {
      font-size: var(--ha-font-size-s, 12px);
      color: var(--unraid-subtext);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .header-actions {
      display: flex;
      align-items: center;
      gap: var(--ha-space-2, 8px);
      flex-shrink: 0;
    }

    /* Badges / Chips */
    .badge {
      display: inline-flex;
      align-items: center;
      gap: var(--ha-space-2, 8px);
      padding: calc(var(--ha-space-1, 4px) * 0.75) var(--ha-space-2, 8px);
      border-radius: var(--ha-border-radius-md, 8px);
      font-size: var(--ha-font-size-s, 12px);
      font-weight: var(--ha-font-weight-bold, 700);
      line-height: 1;
      white-space: nowrap;
    }

    .badge-online {
      background: color-mix(in srgb, var(--unraid-online) 15%, transparent);
      color: var(--unraid-online);
      border: 1px solid color-mix(in srgb, var(--unraid-online) 25%, transparent);
    }

    .badge-warning {
      background: color-mix(in srgb, var(--unraid-warning) 15%, transparent);
      color: var(--unraid-warning);
      border: 1px solid color-mix(in srgb, var(--unraid-warning) 25%, transparent);
    }

    .badge-error {
      background: color-mix(in srgb, var(--unraid-error) 15%, transparent);
      color: var(--unraid-error);
      border: 1px solid color-mix(in srgb, var(--unraid-error) 25%, transparent);
    }

    .badge-standby {
      background: color-mix(in srgb, var(--unraid-standby) 15%, transparent);
      color: var(--unraid-standby);
      border: 1px solid color-mix(in srgb, var(--unraid-standby) 25%, transparent);
    }

    .pulse-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: currentColor;
    }

    /* Conic Ring Gauges */
    .rings-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(85px, 1fr));
      gap: var(--ha-space-2, 8px);
    }

    .ups-rings { grid-template-columns: repeat(2, minmax(0, 1fr)); }

    .ring-card {
      background: color-mix(in srgb, var(--unraid-text) 3%, transparent);
      border: 1px solid var(--unraid-border);
      border-radius: var(--ha-border-radius-lg, 12px);
      padding: var(--ha-space-2, 8px) var(--ha-space-2, 8px);
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      gap: var(--ha-space-2, 8px);
    }

    .ring-gauge {
      width: 54px;
      height: 54px;
      border-radius: 50%;
      position: relative;
      display: grid;
      place-items: center;
      background: conic-gradient(
        var(--ring-color, var(--unraid-primary)) calc(var(--pct, 0) * 1%),
        color-mix(in srgb, var(--unraid-text) 8%, transparent) 0
      );
      flex-shrink: 0;
    }

    .ring-gauge::after {
      content: "";
      position: absolute;
      inset: 6px;
      border-radius: 50%;
      background: var(--unraid-card-bg);
    }

    .ring-content {
      position: relative;
      z-index: 2;
      font-size: var(--ha-font-size-s, 12px);
      font-weight: var(--ha-font-weight-bold, 700);
      color: var(--unraid-text);
    }

    .ring-label {
      font-size: var(--ha-font-size-s, 12px);
      font-weight: var(--ha-font-weight-bold, 700);
      color: var(--unraid-text);
      line-height: 1.1;
    }

    .ring-subtext {
      font-size: var(--ha-font-size-s, 12px);
      color: var(--unraid-subtext);
      line-height: 1.1;
      overflow-wrap: anywhere;
    }

    /* Progress Bars */
    .progress-bar {
      width: 100%;
      height: 6px;
      background: color-mix(in srgb, var(--unraid-text) 10%, transparent);
      border-radius: var(--ha-border-radius-sm, 4px);
      overflow: hidden;
    }

    .progress-fill {
      height: 100%;
      background: var(--fill-color, var(--unraid-accent));
      border-radius: var(--ha-border-radius-sm, 4px);
      transition: width var(--ha-animation-duration-normal, 250ms) ease;
    }

    /* Lists / Tables */
    .item-list {
      display: flex;
      flex-direction: column;
      gap: var(--ha-space-2, 8px);
    }

    .list-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: var(--ha-space-2, 8px) var(--ha-space-3, 12px);
      border-radius: var(--ha-border-radius-md, 8px);
      background: color-mix(in srgb, var(--unraid-text) 3%, transparent);
      border: 1px solid var(--unraid-border);
      gap: var(--ha-space-2, 8px);
      font-size: var(--ha-font-size-s, 12px);
      transition: border-color var(--ha-animation-duration-fast, 150ms) ease;
    }

    .list-row:hover {
      border-color: color-mix(in srgb, var(--unraid-accent) 40%, transparent);
    }

    .row-left {
      display: flex;
      align-items: center;
      gap: var(--ha-space-2, 8px);
      min-width: 0;
      flex: 1;
    }

    .row-right {
      display: flex;
      align-items: center;
      gap: var(--ha-space-2, 8px);
      flex-shrink: 0;
    }

    /* Disk / Storage Item Lists */
    .disk-list {
      display: flex;
      flex-direction: column;
      gap: var(--ha-space-2, 8px);
    }

    .disk-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: var(--ha-space-2, 8px) var(--ha-space-3, 12px);
      border-radius: var(--ha-border-radius-md, 8px);
      background: color-mix(in srgb, var(--unraid-text) 3%, transparent);
      border: 1px solid var(--unraid-border);
      gap: var(--ha-space-2, 8px);
      font-size: var(--ha-font-size-s, 12px);
      transition: border-color var(--ha-animation-duration-fast, 150ms) ease;
    }

    .disk-row:hover {
      border-color: color-mix(in srgb, var(--unraid-accent) 40%, transparent);
    }

    .disk-main {
      display: flex;
      align-items: center;
      gap: var(--ha-space-2, 8px);
      min-width: 0;
      flex: 1;
    }

    .disk-icon {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 28px;
      height: 28px;
      border-radius: var(--ha-border-radius-md, 8px);
      flex-shrink: 0;
      background: color-mix(in srgb, var(--unraid-text) 6%, transparent);
      color: var(--unraid-subtext);
    }

    .disk-icon.disk-online {
      background: color-mix(in srgb, var(--unraid-online) 12%, transparent);
      color: var(--unraid-online);
    }

    .disk-icon.disk-standby {
      background: color-mix(in srgb, var(--unraid-standby) 12%, transparent);
      color: var(--unraid-standby);
    }

    .disk-icon.disk-warning {
      background: color-mix(in srgb, var(--unraid-warning) 12%, transparent);
      color: var(--unraid-warning);
    }

    .disk-info {
      display: flex;
      flex-direction: column;
      min-width: 0;
      gap: 2px;
    }

    .disk-name {
      font-weight: var(--ha-font-weight-bold, 700);
      color: var(--unraid-text);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .disk-subtext {
      font-size: var(--ha-font-size-s, 12px);
      color: var(--unraid-subtext);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .disk-meta {
      display: flex;
      align-items: center;
      gap: var(--ha-space-2, 8px);
      flex-shrink: 0;
    }

    .disk-temp {
      font-weight: var(--ha-font-weight-bold, 700);
      font-size: var(--ha-font-size-s, 12px);
      color: var(--unraid-text);
    }

    /* Empty States */
    .empty-state {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: var(--ha-space-6, 24px) var(--ha-space-4, 16px);
      gap: var(--ha-space-2, 8px);
      color: var(--unraid-subtext);
    }

    .empty-title {
      font-size: var(--ha-font-size-m, 14px);
      font-weight: var(--ha-font-weight-bold, 700);
      color: var(--unraid-text);
    }

    .empty-subtext {
      font-size: var(--ha-font-size-s, 12px);
      max-width: 320px;
      line-height: 1.3;
    }

    /* Buttons */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: var(--ha-space-2, 8px);
      padding: var(--ha-space-1, 4px) var(--ha-space-3, 12px);
      border-radius: var(--ha-border-radius-md, 8px);
      font-size: var(--ha-font-size-s, 12px);
      font-weight: var(--ha-font-weight-bold, 700);
      border: 1px solid var(--unraid-border);
      background: color-mix(in srgb, var(--unraid-text) 6%, transparent);
      color: var(--unraid-text);
      cursor: pointer;
      transition: all var(--ha-animation-duration-fast, 150ms) ease;
    }

    .btn:hover {
      background: color-mix(in srgb, var(--unraid-text) 12%, transparent);
    }

    .btn-danger {
      color: var(--unraid-error);
      border-color: var(--unraid-error);
    }

    .btn-primary {
      background: var(--unraid-accent);
      color: var(--unraid-on-primary);
      border-color: transparent;
    }

    .btn-primary:hover {
      filter: brightness(1.1);
    }

    .btn-icon {
      padding: var(--ha-space-2, 8px);
      border-radius: var(--ha-border-radius-md, 8px);
      border: 1px solid transparent;
      background: transparent;
      color: var(--unraid-subtext);
      cursor: pointer;
    }

    /* Compact controls inside dense rows and tiles: 3px 8px and 2px at the
       default spacing scale, the sizes these rows were designed with. */
    .btn.btn-compact {
      padding: calc(var(--ha-space-1, 4px) * 0.75) var(--ha-space-2, 8px);
    }

    .btn-icon.btn-compact {
      padding: calc(var(--ha-space-1, 4px) / 2);
    }

    .badge.badge-compact {
      padding-block: 1px;
    }

    .btn-icon:hover {
      background: color-mix(in srgb, var(--unraid-text) 8%, transparent);
      color: var(--unraid-text);
    }

    .btn, .tab-btn {
      min-block-size: 44px;
      min-inline-size: 44px;
    }

    .btn-icon {
      display: inline-grid;
      place-items: center;
      min-block-size: 48px;
      min-inline-size: 48px;
    }

    :where(button, a, input, select, [tabindex]):focus-visible {
      outline: 2px solid var(--unraid-focus);
      outline-offset: 2px;
    }

    button.badge {
      min-block-size: 44px;
    }

    dialog {
      max-width: min(420px, calc(100vw - 64px));
      border: 1px solid var(--unraid-border);
      border-radius: var(--unraid-radius);
      padding: var(--ha-space-6, 24px);
      color: var(--unraid-text);
      background: var(--unraid-card-bg);
    }
    /* Match HA's dialog scrim: a themeable filter over the page, no colour layer. */
    dialog::backdrop {
      background: transparent;
      backdrop-filter: var(--ha-dialog-scrim-backdrop-filter, brightness(68%));
    }
    dialog h2 { margin-block-start: 0; font-size: var(--ha-font-size-xl, 20px); }
    .dialog-actions { display: flex; justify-content: flex-end; gap: var(--ha-space-2, 8px); }

    .btn:disabled, .btn-icon:disabled { cursor: default; opacity: 0.5; }

    @container unraid-card (max-width: 450px) {
      .list-row, .disk-row, .row-left, .row-right, .disk-meta, .container-tile { flex-wrap: wrap; }
      .row-left { min-width: 0; flex-basis: 100%; }
      .row-right, .disk-meta { margin-inline-start: auto; }
      .network-row, .network-row [data-block] { flex-wrap: wrap; }
      .network-row span { min-inline-size: 0; flex-wrap: wrap; }
      .network-row .ltr-value { overflow-wrap: anywhere; }
    }

    @container unraid-card (max-width: 320px) {
      .header { flex-wrap: wrap; }
      .header-main { flex-basis: 100%; }
      .header-actions { flex-wrap: wrap; min-inline-size: 0; max-inline-size: 100%; }
      .header-actions .badge { white-space: normal; overflow-wrap: anywhere; }
      .ring-subtext {
        max-inline-size: 100%;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .ups-rings { grid-template-columns: minmax(0, 1fr); }
      .gpu-header { flex-wrap: wrap; }
      .gpu-name { flex-basis: 100%; }
      .gpu-driver { max-inline-size: 100%; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        transition: none !important;
        animation: none !important;
      }
    }

    /* Docker Containers Grid View (like Unraid GUI) */
    .container-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(min(100%, 200px), 1fr));
      gap: var(--ha-space-2, 8px);
    }

    .container-tile {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: var(--ha-space-2, 8px) var(--ha-space-2, 8px);
      border-radius: var(--ha-border-radius-md, 8px);
      background: color-mix(in srgb, var(--unraid-text) 4%, transparent);
      border: 1px solid var(--unraid-border);
      gap: var(--ha-space-2, 8px);
      transition: all var(--ha-animation-duration-fast, 150ms) ease;
    }

    .container-tile:hover {
      border-color: var(--unraid-accent);
    }

    .tile-name {
      font-size: var(--ha-font-size-s, 12px);
      font-weight: var(--ha-font-weight-bold, 700);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      min-width: 0;
    }

    .tile-name.btn {
      min-width: 44px;
      background: transparent;
      border: none;
      padding-inline: 0;
      justify-content: flex-start;
      text-align: start;
      font-size: var(--ha-font-size-s, 12px);
    }


    .status-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      flex-shrink: 0;
    }

    .status-dot.online {
      background: var(--unraid-online);
    }

    .status-dot.offline {
      background: var(--unraid-error);
      border-radius: 2px;
    }

    /* Docker and VM resource icons (entity_picture) beside the status dot */
    .resource-icon {
      object-fit: contain;
      border-radius: var(--ha-border-radius-sm, 4px);
      flex-shrink: 0;
    }

    .resource-icon-grid {
      inline-size: 24px;
      block-size: 24px;
    }

    .resource-icon-row {
      inline-size: 28px;
      block-size: 28px;
    }

    /* Section divider */
    .divider {
      height: 1px;
      background: var(--unraid-border);
      width: 100%;
      margin-block: var(--ha-space-1, 4px);
    }

    /* Details Rows */
    .detail-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: var(--ha-space-2, 8px);
      font-size: var(--ha-font-size-s, 12px);
    }

    .detail-item {
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .detail-label {
      color: var(--unraid-subtext);
      font-size: var(--ha-font-size-s, 12px);
    }

    .detail-val {
      font-weight: var(--ha-font-weight-bold, 700);
      color: var(--unraid-text);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    /* Tab strip for unified dashboard card */
    .tab-strip {
      display: flex;
      gap: var(--ha-space-2, 8px);
      overflow-x: auto;
      scrollbar-width: thin;
      border-block-end: 1px solid var(--unraid-border);
      padding-block-end: var(--ha-space-2, 8px);
    }

    .tab-btn {
      flex-shrink: 0;
      white-space: nowrap;
      padding: var(--ha-space-1, 4px) var(--ha-space-2, 8px);
      border-radius: var(--ha-border-radius-md, 8px);
      font-size: var(--ha-font-size-s, 12px);
      font-weight: var(--ha-font-weight-bold, 700);
      background: transparent;
      border: none;
      color: var(--unraid-subtext);
      cursor: pointer;
      white-space: nowrap;
      display: inline-flex;
      align-items: center;
      gap: var(--ha-space-1, 4px);
      transition: all var(--ha-animation-duration-fast, 150ms) ease;
    }

    .tab-btn:hover {
      color: var(--unraid-text);
      background: color-mix(in srgb, var(--unraid-text) 5%, transparent);
    }

    .tab-btn.active {
      background: color-mix(in srgb, var(--unraid-accent) 15%, transparent);
      color: var(--unraid-accent);
    }
  `];function un(e,t,n,r){let i=new CustomEvent(t,{bubbles:r?.bubbles??!0,cancelable:!!r?.cancelable,composed:r?.composed??!0,detail:n});return e.dispatchEvent(i),i}var K=`M13,13H11V7H13M13,17H11V15H13M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z`,dn=`M21,19V20H3V19L5,17V11C5,7.9 7.03,5.17 10,4.29C10,4.19 10,4.1 10,4A2,2 0 0,1 12,2A2,2 0 0,1 14,4C14,4.1 14,4.19 14,4.29C16.97,5.17 19,7.9 19,11V17L21,19M14,21A2,2 0 0,1 12,23A2,2 0 0,1 10,21`,er=`M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22 22 17.5 22 12 17.5 2 12 2M10 17L5 12L6.41 10.59L10 14.17L17.59 6.58L19 8L10 17Z`,tr=`M12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22C6.47,22 2,17.5 2,12A10,10 0 0,1 12,2M12.5,7V12.25L17,14.92L16.25,16.15L11,13V7H12.5Z`,nr=`M12,3C7.58,3 4,4.79 4,7C4,9.21 7.58,11 12,11C16.42,11 20,9.21 20,7C20,4.79 16.42,3 12,3M4,9V12C4,14.21 7.58,16 12,16C16.42,16 20,14.21 20,12V9C20,11.21 16.42,13 12,13C7.58,13 4,11.21 4,9M4,14V17C4,19.21 7.58,21 12,21C16.42,21 20,19.21 20,17V14C20,16.21 16.42,18 12,18C7.58,18 4,16.21 4,14Z`,rr=`M21.81 10.25C21.75 10.21 21.25 9.82 20.17 9.82C19.89 9.82 19.61 9.85 19.33 9.9C19.12 8.5 17.95 7.79 17.9 7.76L17.61 7.59L17.43 7.86C17.19 8.22 17 8.63 16.92 9.05C16.72 9.85 16.84 10.61 17.25 11.26C16.76 11.54 15.96 11.61 15.79 11.61H2.62C2.28 11.61 2 11.89 2 12.24C2 13.39 2.18 14.54 2.58 15.62C3.03 16.81 3.71 17.69 4.58 18.23C5.56 18.83 7.17 19.17 9 19.17C9.79 19.17 10.61 19.1 11.42 18.95C12.54 18.75 13.62 18.36 14.61 17.79C15.43 17.32 16.16 16.72 16.78 16C17.83 14.83 18.45 13.5 18.9 12.35H19.09C20.23 12.35 20.94 11.89 21.33 11.5C21.59 11.26 21.78 10.97 21.92 10.63L22 10.39L21.81 10.25M3.85 11.24H5.61C5.69 11.24 5.77 11.17 5.77 11.08V9.5C5.77 9.42 5.7 9.34 5.61 9.34H3.85C3.76 9.34 3.69 9.41 3.69 9.5V11.08C3.7 11.17 3.76 11.24 3.85 11.24M6.28 11.24H8.04C8.12 11.24 8.2 11.17 8.2 11.08V9.5C8.2 9.42 8.13 9.34 8.04 9.34H6.28C6.19 9.34 6.12 9.41 6.12 9.5V11.08C6.13 11.17 6.19 11.24 6.28 11.24M8.75 11.24H10.5C10.6 11.24 10.67 11.17 10.67 11.08V9.5C10.67 9.42 10.61 9.34 10.5 9.34H8.75C8.67 9.34 8.6 9.41 8.6 9.5V11.08C8.6 11.17 8.66 11.24 8.75 11.24M11.19 11.24H12.96C13.04 11.24 13.11 11.17 13.11 11.08V9.5C13.11 9.42 13.05 9.34 12.96 9.34H11.19C11.11 9.34 11.04 9.41 11.04 9.5V11.08C11.04 11.17 11.11 11.24 11.19 11.24M6.28 9H8.04C8.12 9 8.2 8.91 8.2 8.82V7.25C8.2 7.16 8.13 7.09 8.04 7.09H6.28C6.19 7.09 6.12 7.15 6.12 7.25V8.82C6.13 8.91 6.19 9 6.28 9M8.75 9H10.5C10.6 9 10.67 8.91 10.67 8.82V7.25C10.67 7.16 10.61 7.09 10.5 7.09H8.75C8.67 7.09 8.6 7.15 8.6 7.25V8.82C8.6 8.91 8.66 9 8.75 9M11.19 9H12.96C13.04 9 13.11 8.91 13.11 8.82V7.25C13.11 7.16 13.04 7.09 12.96 7.09H11.19C11.11 7.09 11.04 7.15 11.04 7.25V8.82C11.04 8.91 11.11 9 11.19 9M11.19 6.72H12.96C13.04 6.72 13.11 6.65 13.11 6.56V5C13.11 4.9 13.04 4.83 12.96 4.83H11.19C11.11 4.83 11.04 4.89 11.04 5V6.56C11.04 6.64 11.11 6.72 11.19 6.72M13.65 11.24H15.41C15.5 11.24 15.57 11.17 15.57 11.08V9.5C15.57 9.42 15.5 9.34 15.41 9.34H13.65C13.57 9.34 13.5 9.41 13.5 9.5V11.08C13.5 11.17 13.57 11.24 13.65 11.24`,ir=`M5,20H19V18H5M19,9H15V3H9V9H5L12,16L19,9Z`,ar=`M7,15H9V18H11V15H13V18H15V15H17V18H19V9H15V6H9V9H5V18H7V15M4.38,3H19.63C20.94,3 22,4.06 22,5.38V19.63A2.37,2.37 0 0,1 19.63,22H4.38C3.06,22 2,20.94 2,19.63V5.38C2,4.06 3.06,3 4.38,3Z`,or=`M2,7V8.5H3V17H4.5V7C3.7,7 2.8,7 2,7M6,7V7L6,16H7V17H14V16H22V7H6M17.5,9A2.5,2.5 0 0,1 20,11.5A2.5,2.5 0 0,1 17.5,14A2.5,2.5 0 0,1 15,11.5A2.5,2.5 0 0,1 17.5,9Z`,sr=`M12,11A1,1 0 0,0 11,12A1,1 0 0,0 12,13A1,1 0 0,0 13,12A1,1 0 0,0 12,11M12.5,2C17,2 17.11,5.57 14.75,6.75C13.76,7.24 13.32,8.29 13.13,9.22C13.61,9.42 14.03,9.73 14.35,10.13C18.05,8.13 22.03,8.92 22.03,12.5C22.03,17 18.46,17.1 17.28,14.73C16.78,13.74 15.72,13.3 14.79,13.11C14.59,13.59 14.28,14 13.88,14.34C15.87,18.03 15.08,22 11.5,22C7,22 6.91,18.42 9.27,17.24C10.25,16.75 10.69,15.71 10.89,14.79C10.4,14.59 9.97,14.27 9.65,13.87C5.96,15.85 2,15.07 2,11.5C2,7 5.56,6.89 6.74,9.26C7.24,10.25 8.29,10.68 9.22,10.87C9.41,10.39 9.73,9.97 10.14,9.65C8.15,5.96 8.94,2 12.5,2Z`,cr=`M7,2V13H10V22L17,10H13L17,2H7Z`,lr=`M10,4H4C2.89,4 2,4.89 2,6V18A2,2 0 0,0 4,20H20A2,2 0 0,0 22,18V8C22,6.89 21.1,6 20,6H12L10,4Z`,ur=`M6,2H18A2,2 0 0,1 20,4V20A2,2 0 0,1 18,22H6A2,2 0 0,1 4,20V4A2,2 0 0,1 6,2M12,4A6,6 0 0,0 6,10C6,13.31 8.69,16 12.1,16L11.22,13.77C10.95,13.29 11.11,12.68 11.59,12.4L12.45,11.9C12.93,11.63 13.54,11.79 13.82,12.27L15.74,14.69C17.12,13.59 18,11.9 18,10A6,6 0 0,0 12,4M12,9A1,1 0 0,1 13,10A1,1 0 0,1 12,11A1,1 0 0,1 11,10A1,1 0 0,1 12,9M7,18A1,1 0 0,0 6,19A1,1 0 0,0 7,20A1,1 0 0,0 8,19A1,1 0 0,0 7,18M12.09,13.27L14.58,19.58L17.17,18.08L12.95,12.77L12.09,13.27Z`,dr=`M12 9A1 1 0 1 0 13 10A1 1 0 0 0 12 9M12 9A1 1 0 1 0 13 10A1 1 0 0 0 12 9M18 2H6A2 2 0 0 0 4 4V13.09A5.47 5.47 0 0 1 5 13A5.71 5.71 0 0 1 7 13.36A6 6 0 1 1 15.71 14.69L13.79 12.27A1 1 0 0 0 12.42 11.9L11.56 12.4A1 1 0 0 0 11.19 13.77L12.1 16A6.12 6.12 0 0 1 10 15.62A6 6 0 0 1 10.19 22H18A2 2 0 0 0 20 20V4A2 2 0 0 0 18 2M14.58 19.58L12.09 13.27L12.95 12.77L17.17 18.08M12 11A1 1 0 1 0 11 10A1 1 0 0 0 12 11M9 20H6V23H4V20H1V18H4V15H6V18H9Z`,ei=`M13,9H11V7H13M13,17H11V11H13M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z`,ti=`M4,1C2.89,1 2,1.89 2,3V7C2,8.11 2.89,9 4,9H1V11H13V9H10C11.11,9 12,8.11 12,7V3C12,1.89 11.11,1 10,1H4M4,3H10V7H4V3M3,13V18L3,20H10V18H5V13H3M14,13C12.89,13 12,13.89 12,15V19C12,20.11 12.89,21 14,21H11V23H23V21H20C21.11,21 22,20.11 22,19V15C22,13.89 21.11,13 20,13H14M14,15H20V19H14V15Z`,ni=`M21,16H3V4H21M21,2H3C1.89,2 1,2.89 1,4V16A2,2 0 0,0 3,18H10V20H8V22H16V20H14V18H21A2,2 0 0,0 23,16V4C23,2.89 22.1,2 21,2Z`,ri=`M8,5.14V19.14L19,12.14L8,5.14Z`,ii=`M16.56,5.44L15.11,6.89C16.84,7.94 18,9.83 18,12A6,6 0 0,1 12,18A6,6 0 0,1 6,12C6,9.83 7.16,7.94 8.88,6.88L7.44,5.44C5.36,6.88 4,9.28 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12C20,9.28 18.64,6.88 16.56,5.44M13,3H11V13H13`,ai=`M12,4C14.1,4 16.1,4.8 17.6,6.3C20.7,9.4 20.7,14.5 17.6,17.6C15.8,19.5 13.3,20.2 10.9,19.9L11.4,17.9C13.1,18.1 14.9,17.5 16.2,16.2C18.5,13.9 18.5,10.1 16.2,7.7C15.1,6.6 13.5,6 12,6V10.6L7,5.6L12,0.6V4M6.3,17.6C3.7,15 3.3,11 5.1,7.9L6.6,9.4C5.5,11.6 5.9,14.4 7.8,16.2C8.3,16.7 8.9,17.1 9.6,17.4L9,19.4C8,19 7.1,18.4 6.3,17.6Z`,oi=`M4,1H20A1,1 0 0,1 21,2V6A1,1 0 0,1 20,7H4A1,1 0 0,1 3,6V2A1,1 0 0,1 4,1M4,9H20A1,1 0 0,1 21,10V14A1,1 0 0,1 20,15H4A1,1 0 0,1 3,14V10A1,1 0 0,1 4,9M4,17H20A1,1 0 0,1 21,18V22A1,1 0 0,1 20,23H4A1,1 0 0,1 3,22V18A1,1 0 0,1 4,17M9,5H10V3H9V5M9,13H10V11H9V13M9,21H10V19H9V21M5,3V5H7V3H5M5,11V13H7V11H5M5,19V21H7V19H5Z`,si=`M13,19H14A1,1 0 0,1 15,20H22V22H15A1,1 0 0,1 14,23H10A1,1 0 0,1 9,22H2V20H9A1,1 0 0,1 10,19H11V17H4A1,1 0 0,1 3,16V12A1,1 0 0,1 4,11H20A1,1 0 0,1 21,12V16A1,1 0 0,1 20,17H13V19M4,3H20A1,1 0 0,1 21,4V8A1,1 0 0,1 20,9H4A1,1 0 0,1 3,8V4A1,1 0 0,1 4,3M9,7H10V5H9V7M9,15H10V13H9V15M5,5V7H7V5H5M5,13V15H7V13H5Z`,ci=`M12,1L3,5V11C3,16.55 6.84,21.74 12,23C17.16,21.74 21,16.55 21,11V5M11,7H13V13H11M11,15H13V17H11`,li=`M10,17L6,13L7.41,11.59L10,14.17L16.59,7.58L18,9M12,1L3,5V11C3,16.55 6.84,21.74 12,23C17.16,21.74 21,16.55 21,11V5L12,1Z`,ui=`M18,18H6V6H18V18Z`,di=`M9,16V10H5L12,3L19,10H15V16H9M5,20V18H19V20H5Z`,ea=`M8 15C8.55 15 9 15.45 9 16C9 16.55 8.55 17 8 17C7.45 17 7 16.55 7 16C7 15.45 7.45 15 8 15M15.07 4.69L16.5 6.1L15.07 7.5L13.66 6.1L15.07 4.69M17.9 7.5L19.31 8.93L17.9 10.34L16.5 8.93L17.9 7.5M8 13C6.34 13 5 14.34 5 16C5 17.66 6.34 19 8 19C9.66 19 11 17.66 11 16C11 14.34 9.66 13 8 13M9.77 4.33L10.5 5.08L14.29 1.29C14.47 1.11 14.72 1 15 1C15.28 1 15.53 1.11 15.71 1.29L22.78 8.36L22.78 8.37C22.92 8.54 23 8.76 23 9C23 9.3 22.87 9.57 22.66 9.76L22.66 9.76L18.93 13.5L19.67 14.23L12.95 20.95C11.68 22.22 9.93 23 8 23C4.13 23 1 19.87 1 16C1 14.07 1.78 12.32 3.05 11.05L9.77 4.33M20.59 9L15 3.41L11.93 6.5L17.5 12.08L20.59 9Z`,ta=`M3,11H11V3H3M3,21H11V13H3M13,21H21V13H13M13,3V11H21V3`,na=`M9,5V9H21V5M9,19H21V15H9M9,14H21V10H9M4,9H8V5H4M4,19H8V15H4M4,14H8V10H4V14Z`,ra=`M22.7,19L13.6,9.9C14.5,7.6 14,4.9 12.1,3C10.1,1 7.1,0.6 4.7,1.7L9,6L6,9L1.6,4.7C0.4,7.1 0.9,10.1 2.9,12.1C4.8,14 7.5,14.5 9.8,13.6L18.9,22.7C19.3,23.1 19.9,23.1 20.3,22.7L22.6,20.4C23.1,20 23.1,19.3 22.7,19Z`;function q(e,t=20,n=`icon`){return R`
    <svg
      class="${n}"
      style="width: ${t}px; height: ${t}px;"
      viewBox="0 0 24 24"
    >
      <path d="${e}" fill="currentColor"></path>
    </svg>
  `}var ia=[`unavailable`,`unknown`,`none`,`--`,``],aa=64,oa=new Map,sa=new Map;function ca(e,t,n,r){let i=e.get(t);if(i)return i;try{i=n()}catch{i=r()}return e.size>=aa&&e.clear(),e.set(t,i),i}function J(e,t,n={}){let r=function(e){if(e)switch(e.number_format){case`comma_decimal`:return[`en-US`,`en`];case`decimal_comma`:return[`de`,`es`,`it`];case`space_comma`:return[`fr`,`sv`,`cs`];case`quote_decimal`:return[`de-CH`];case`system`:return;case`none`:return`en-US`;default:return e.language}}(t),i={maximumFractionDigits:Math.max(2,n.minimumFractionDigits??0),...n,...t?.number_format===`none`?{useGrouping:!1}:{}};return ca(oa,JSON.stringify([r,i]),()=>new Intl.NumberFormat(r,i),()=>new Intl.NumberFormat(void 0,i)).format(e)}var la={"bit/s":[1,[`bit/s`,`kbit/s`,`Mbit/s`,`Gbit/s`]],"kbit/s":[1e3,[`bit/s`,`kbit/s`,`Mbit/s`,`Gbit/s`]],"Mbit/s":[1e6,[`bit/s`,`kbit/s`,`Mbit/s`,`Gbit/s`]],"Gbit/s":[1e9,[`bit/s`,`kbit/s`,`Mbit/s`,`Gbit/s`]],"B/s":[1,[`B/s`,`kB/s`,`MB/s`,`GB/s`]],"kB/s":[1e3,[`B/s`,`kB/s`,`MB/s`,`GB/s`]],"MB/s":[1e6,[`B/s`,`kB/s`,`MB/s`,`GB/s`]],"GB/s":[1e9,[`B/s`,`kB/s`,`MB/s`,`GB/s`]]};function ua(e){return{minimumFractionDigits:e,maximumFractionDigits:e}}function da(e){let t=e?.state?.toLowerCase().trim();if(t===void 0||ia.includes(t))return;let n=parseFloat(t);return Number.isFinite(n)?{value:n,raw:t}:void 0}function eo(e){return Math.min(/\.(\d+)/.exec(e)?.[1]?.length??0,20)}function Y(e,t){if(e==null)return;if(typeof e==`number`)return Number.isFinite(e)?J(e,t):void 0;let n=e.trim();if(ia.includes(n.toLowerCase()))return;let r=Number(n);return Number.isFinite(r)?J(r,t,ua(eo(n))):n}function to(e,t){return e>=1e3?`${J(e/1e3,t)} Gbps`:`${J(e,t)} Mbps`}function no(e,t){let n=da(e);if(!n)return`--`;let{value:r}=n,i=String(e?.attributes?.unit_of_measurement??`MB/s`),a=la[i];if(!a)return`${J(r,t,ua(2))} ${i}`;let[o,s]=a;if(r<=0)return`${J(0,t)} ${s[1]}`;let c=r*o,l=Math.max(1,Math.min(s.length-1,Math.floor(Math.log10(c)/3)));return`${J(c/10**(l*3),t,ua(l===1?1:2))} ${s[l]}`}function ro(e,t,n=``){let r=da(e);if(!r)return;let{value:i,raw:a}=r,o=[`B`,`kB`,`MB`,`GB`,`TB`,`PB`],s=String(e?.attributes?.unit_of_measurement||n),c=o.indexOf(s);if(c<0){let e=J(i,t,ua(eo(a)));return s?`${e} ${s}`:e}let l=i;for(;l>=1e3&&c<o.length-1;)l/=1e3,c+=1;return`${J(l,t,ua(1))} ${o[c]}`}function io(e,t,n){if(!e||e===`unavailable`||e===`unknown`)return`--`;if(e.includes(`T`)||/^\d{4}-\d{2}-\d{2}/.test(e)){let r=new Date(e);if(!isNaN(r.getTime()))return function(e,t){let n={year:`numeric`,month:`short`,day:`numeric`,minute:`2-digit`};if(!e){let e=()=>new Intl.DateTimeFormat(void 0,{...n,hour:`2-digit`});return ca(sa,`browser`,e,e)}let r=function(e){if(e.time_format===`language`||e.time_format===`system`){let t=e.time_format===`language`?e.language:void 0;return!!ca(sa,JSON.stringify([`hour12`,t]),()=>new Intl.DateTimeFormat(t,{hour:`numeric`}),()=>new Intl.DateTimeFormat(void 0,{hour:`numeric`})).resolvedOptions().hour12}return e.time_format===`12`}(e),i={...n,hour:r?`numeric`:`2-digit`,hourCycle:r?`h12`:`h23`},a=e.time_zone===`server`&&t?t:void 0;return ca(sa,JSON.stringify([e.language,r,a]),()=>new Intl.DateTimeFormat(e.language,{...i,timeZone:a}),()=>{for(let[t,n]of[[e.language,void 0],[void 0,a]])try{return new Intl.DateTimeFormat(t,{...i,timeZone:n})}catch{}return new Intl.DateTimeFormat(void 0,i)})}(t,n).format(r)}return e}var X=class extends G{static styles=ln;static editorTag=``;static async getConfigElement(){return document.createElement(this.editorTag)}static getStubConfig(e){let t=Object.values(e?.devices??{}).find(e=>!e.via_device_id&&!e.parent_device_id&&e.identifiers?.some(([e])=>e===`unraid_management_agent`));return t?{server:t.id}:{}}static properties={hass:{attribute:!1},config:{attribute:!1}};_agentStates;_agentStatesHass;_agentStatesConfig;_registryCache;_registryRequest=0;constructor(){super(),this.config={type:``}}slugifyDeviceName(e){return e.normalize(`NFKD`).replace(/[\u0300-\u036f]/g,``).toLowerCase().replace(/[^a-z0-9]+/g,`_`).replace(/^_+|_+$/g,``)}entityName(e,t){try{if(typeof this.hass?.formatEntityName==`function`){let t=this.hass.formatEntityName(e);if(typeof t==`string`&&t.trim())return t}}catch{}return t}willUpdate(e){super.willUpdate(e),this._agentStates=void 0,e.has(`config`)&&(this.config.embedded?this.setAttribute(`embedded`,``):this.removeAttribute(`embedded`))}setConfig(e){if(!e||typeof e!=`object`||Array.isArray(e)||e.type!==void 0&&typeof e.type!=`string`)throw Error(`Invalid card configuration`);this.config={type:``,...e},this.config.embedded?this.setAttribute(`embedded`,``):this.removeAttribute(`embedded`)}getCardSize(){return 4}getGridOptions(){return{columns:12,min_columns:6}}getUnraidDevices(){return this.hass?.devices?Object.values(this.hass.devices).filter(e=>!e.via_device_id&&!e.parent_device_id&&this.isUnraidDevice(e)):[]}isUnraidDevice(e){return e.identifiers?.some(([e])=>e===`unraid_management_agent`)??!1}getActiveDevice(){let e=this.getUnraidDevices();if(e.length!==0){if(this.config.server){let t=e.find(e=>e.id===this.config.server||e.name?.toLowerCase()===this.config.server?.toLowerCase()||e.name_by_user?.toLowerCase()===this.config.server?.toLowerCase());if(t)return t}return this.config.server?void 0:e[0]}}get agentStates(){if(this._agentStates&&this._agentStatesHass===this.hass&&this._agentStatesConfig===this.config)return this._agentStates;let e=this.getActiveDevice();if(!e||!this.hass?.entities)return{};let t=this.getServerDeviceIds(e.id);return this._agentStatesHass=this.hass,this._agentStatesConfig=this.config,this._agentStates=Object.fromEntries(Object.entries(this.hass.states).filter(([e])=>{let n=this.hass?.entities?.[e];return n?.platform===`unraid_management_agent`&&!!n.device_id&&t.has(n.device_id)})),this._agentStates}connectedCallback(){super.connectedCallback(),this.requestUpdate()}disconnectedCallback(){super.disconnectedCallback(),this._registryRequest+=1,this._registryCache=void 0}getServerRegistryEntries(){let e=this.hass;if(!e||!this.isConnected)return;let t=this._registryCache;if(!t||t.entities!==e.entities||t.devices!==e.devices||t.callWS!==e.callWS){t={entities:e.entities,devices:e.devices,callWS:e.callWS},this._registryCache=t;let n=++this._registryRequest;e.callWS&&this.fetchRegistryEntries(e,t,n)}let n=this.getActiveDevice();if(!t.entries||!n)return;let r=this.getServerDeviceIds(n.id);return t.entries.filter(e=>e.platform===`unraid_management_agent`&&!!e.device_id&&r.has(e.device_id))}async fetchRegistryEntries(e,t,n){let r;try{r=await e.callWS({type:`config/entity_registry/list`})}catch{}this.isConnected&&n===this._registryRequest&&t.entities===this.hass?.entities&&t.devices===this.hass?.devices&&t.callWS===this.hass?.callWS&&(t.entries=r,this.requestUpdate())}getServerDeviceIds(e){let t=new Set([e]),n=Object.values(this.hass?.devices??{}).filter(e=>this.isUnraidDevice(e)),r=!0;for(;r;){r=!1;for(let e of n)!t.has(e.id)&&(e.via_device_id&&t.has(e.via_device_id)||e.parent_device_id&&t.has(e.parent_device_id))&&(t.add(e.id),r=!0)}return t}isServerOrChildDevice(e,t){return this.getServerDeviceIds(t).has(e)}getEntity(e,t){if(!this.hass?.states)return;let n=this.getActiveDevice(),r=n?.id;if(this.hass.entities&&r){let n=this.getServerDeviceIds(r);for(let i of[!0,!1])for(let a of Object.values(this.hass.entities))if(a.device_id&&(i?a.device_id===r:n.has(a.device_id))&&a.translation_key===e&&(!t||a.entity_id.startsWith(`${t}.`))){let e=this.agentStates[a.entity_id];if(e)return e}}return Object.values(this.agentStates).find(r=>{if(t&&!r.entity_id.startsWith(`${t}.`))return!1;if(this.hass?.entities){let e=this.hass.entities[r.entity_id];if(e&&e.platform!==`unraid_management_agent`)return!1}let i=r.entity_id.split(`.`)[1]||``,a=i.endsWith(`_${e}`)||i===e||e===`uptime`&&(i.endsWith(`_up_since`)||i===`up_since`)||e===`network_interface_ip`&&i.includes(`_network_`)&&(i.endsWith(`_ip`)||i.endsWith(`_ip_address`));if(n?.name){let e=this.slugifyDeviceName(n.name);return a&&i.includes(e)}return a})}getNetworkInterfaces(){if(!this.hass?.states)return[];let e=this.getActiveDevice(),t=e?.name?this.slugifyDeviceName(e.name):void 0,n=new Map;for(let[r,i]of Object.entries(this.agentStates)){if(t&&!r.includes(t))continue;let a=this.hass.entities?.[r]?.device_id;if(e?.id&&a&&a!==e.id)continue;if(r.startsWith(`binary_sensor.`)&&r.includes(`_network_`)){if(r.includes(`_network_service_`))continue;let e=r.match(/_network_(?:([a-zA-Z0-9_-]+)_link|([a-zA-Z0-9_-]+))$/i),t=e?e[1]||e[2]:null;if(t){n.has(t)||n.set(t,{name:t,displayName:t.toUpperCase()}),n.get(t).link=i;continue}}let o=r.match(/_network_([a-zA-Z0-9_-]+)_(inbound(?:_throughput)?|outbound(?:_throughput)?|rx(?:_throughput)?|tx(?:_throughput)?|speed|ip|ip_address|link)$/i);if(!o||!o[1]||!o[2])continue;let s=o[1],c=o[2].toLowerCase();n.has(s)||n.set(s,{name:s,displayName:s.toUpperCase()});let l=n.get(s);c.startsWith(`inbound`)||c.startsWith(`rx`)?l.rx=i:c.startsWith(`outbound`)||c.startsWith(`tx`)?l.tx=i:c===`speed`?l.speed=i:c===`ip`||c===`ip_address`?l.ip=i:c===`link`&&(l.link=i)}return Array.from(n.values()).sort((e,t)=>e.name.localeCompare(t.name,void 0,{numeric:!0}))}getBootDiskEntity(){if(!this.hass?.states)return;let e=this.getActiveDevice(),t=e?.name?this.slugifyDeviceName(e.name):void 0;return Object.values(this.agentStates).find(e=>!e.entity_id.startsWith(`sensor.`)||t&&!e.entity_id.includes(t)?!1:(e.entity_id.includes(`_disk_flash_`)||e.entity_id.includes(`_disk_boot_`)||e.entity_id.endsWith(`_flash_usage`)||e.entity_id.endsWith(`_boot_usage`))&&e.entity_id.endsWith(`_usage`))}getEntities(e,t){if(!this.hass?.states)return[];let n=this.getActiveDevice(),r=n?.id;if(this.hass.entities&&r){let n=this.getServerDeviceIds(r),i=[];for(let r of Object.values(this.hass.entities)){let a=r.translation_key===e||e===`docker_container`&&(r.translation_key===`container`||r.translation_key===`container_device_running`)||e===`docker_container_autostart`&&(r.translation_key===`container_autostart`||r.translation_key===`container_device_autostart`)||e===`docker_container_restart`&&(r.translation_key===`container_restart`||r.translation_key===`container_device_restart`)||e===`docker_container_tailscale_attention`&&(r.translation_key===`container_tailscale_attention`||r.translation_key===`container_device_tailscale_attention`)||e===`virtual_machine`&&(r.translation_key===`vm`||r.translation_key===`vm_power`)||e===`virtual_machine_status`&&r.translation_key===`vm_status`||e===`vm_reboot`&&(r.translation_key===`vm_restart`||r.translation_key===`vm_reboot`);if(r.device_id&&n.has(r.device_id)&&a&&(!t||r.entity_id.startsWith(`${t}.`))){let e=this.agentStates[r.entity_id];e&&i.push(e)}}if(i.length>0)return i}let i=n?.name?this.slugifyDeviceName(n.name):void 0,a=t=>{if(this.hass?.entities){let e=this.hass.entities[t.entity_id];if(e&&e.platform!==`unraid_management_agent`)return!1}if(e===`docker_container`||e===`container`)return t.entity_id.startsWith(`switch.`)&&(t.entity_id.includes(`_container_`)||t.entity_id.includes(`_docker_`))&&!t.entity_id.includes(`_autostart`);if(e===`docker_container_autostart`||e===`container_autostart`)return t.entity_id.startsWith(`switch.`)&&(t.entity_id.includes(`_container_`)||t.entity_id.includes(`_docker_`))&&t.entity_id.includes(`_autostart`);if(e===`docker_container_restart`||e===`container_restart`)return t.entity_id.startsWith(`button.`)&&(t.entity_id.includes(`_container_`)||t.entity_id.includes(`_docker_`))&&(t.entity_id.includes(`_restart`)||t.entity_id.includes(`_reboot`));if(e===`docker_container_tailscale_attention`||e===`container_tailscale_attention`)return t.entity_id.startsWith(`binary_sensor.`)&&(t.entity_id.includes(`_container_`)||t.entity_id.includes(`_docker_`))&&t.entity_id.endsWith(`_tailscale_attention`);if(e===`virtual_machine`||e===`vm`)return t.entity_id.startsWith(`switch.`)&&(t.entity_id.includes(`_vm_`)||t.entity_id.includes(`_virtual_machine_`));if(e===`virtual_machine_status`||e===`vm_status`)return t.entity_id.startsWith(`sensor.`)&&(t.entity_id.includes(`_vm_`)||t.entity_id.includes(`_virtual_machine_`))&&t.entity_id.endsWith(`_status`);if(e===`vm_reboot`||e===`vm_restart`)return t.entity_id.startsWith(`button.`)&&(t.entity_id.includes(`_vm_`)||t.entity_id.includes(`_virtual_machine_`))&&(t.entity_id.includes(`_restart`)||t.entity_id.includes(`_reboot`));if(e===`disk_usage`)return(t.entity_id.includes(`_disk_`)||t.entity_id.includes(`_cache`)||t.entity_id.includes(`_parity`)||t.entity_id.includes(`_boot`)||t.entity_id.includes(`_flash`))&&t.entity_id.endsWith(`_usage`)&&!t.entity_id.includes(`_array_usage`)&&!t.entity_id.includes(`_share_`);if(e===`disk_temperature`)return(t.entity_id.includes(`_disk_`)||t.entity_id.includes(`_cache`)||t.entity_id.includes(`_parity`)||t.entity_id.includes(`_boot`))&&(t.entity_id.endsWith(`_temperature`)||t.entity_id.includes(`_temp`));if(e===`disk_spin`)return(t.entity_id.includes(`_disk_`)||t.entity_id.includes(`_cache`)||t.entity_id.includes(`_parity`))&&t.entity_id.includes(`_spin`);if(e===`disk_health`)return(t.entity_id.includes(`_disk_`)||t.entity_id.includes(`_cache`)||t.entity_id.includes(`_parity`)||t.entity_id.includes(`_boot`))&&(t.entity_id.endsWith(`_health`)||t.entity_id.includes(`_health_`));if(e===`share_usage`||e===`share`)return t.entity_id.includes(`_share_`)&&t.entity_id.endsWith(`_usage`);let n=t.entity_id.split(`.`)[1]||``;return n===e||n.endsWith(`_${e}`)||n.includes(`_${e}_`)||n.startsWith(`${e}_`)},o=Object.values(this.agentStates),s=t?o.filter(e=>e.entity_id.startsWith(`${t}.`)):o;return i?s.filter(e=>e.entity_id.includes(i)&&a(e)):s.filter(e=>a(e))}findEntity(e){if(this.hass?.states)return typeof e==`string`?this.agentStates[e]:Object.values(this.agentStates).find(t=>e.test(t.entity_id))}async toggleEntity(e){if(!this.hass||!this.agentStates[e])return;let t=e.split(`.`)[0]||`homeassistant`;await this.hass.callService(t,`toggle`,{entity_id:e})}async pressButton(e){this.hass&&this.agentStates[e]&&await this.hass.callService(`button`,`press`,{entity_id:e})}openMoreInfo(e){un(this,`hass-more-info`,{entityId:e})}navigate(e,t=!1){e&&(t?window.history.replaceState(null,``,e):window.history.pushState(null,``,e),un(window,`location-changed`,{replace:t}))}renderHeader(e,t,n,r){return this.config.embedded||this.config.hide_header?B:R`
      <div class="header">
        <div class="header-main">
          <div class="header-icon">${q(n,22)}</div>
          <div class="header-titles">
            <span class="header-title">${e}</span>
            <span class="header-subtitle">${t}</span>
          </div>
        </div>
        ${r?R`<div class="header-actions">${r}</div>`:``}
      </div>
    `}},ao={server:`Unraid Management Agent server`,title:`Custom title`,view_mode:`Default view`,show_system_info:`Show system details`},Z=class extends G{static properties={hass:{attribute:!1},_config:{state:!0}};static styles=o`
    .card-config {
      display: flex;
      flex-direction: column;
      gap: var(--ha-space-4, 16px);
      padding-block: var(--ha-space-2, 8px);
      color: var(--primary-text-color);
    }
  `;_computeLabel=e=>ao[e.name]??e.name;_computeHelper=e=>e.name===`server`?`Only servers provided by Unraid Management Agent are listed.`:void 0;setConfig(e){this._config={...e}}_valueChanged(e){if(e.stopPropagation(),!this._config)return;let t={...this._config,...e.detail.value};for(let e of[`server`,`title`])t[e]===``&&delete t[e];this._config=t,un(this,`config-changed`,{config:t})}render(){if(!this._config||!this.hass)return R``;let e=Object.values(this.hass.devices??{}).filter(e=>!e.via_device_id&&!e.parent_device_id&&e.identifiers?.some(([e])=>e===`unraid_management_agent`)),t=this._config.server?e.find(e=>e.id===this._config?.server||e.name?.toLowerCase()===this._config?.server?.toLowerCase()||e.name_by_user?.toLowerCase()===this._config?.server?.toLowerCase()):void 0,n=t?.id??this._config.server??``,r=[{value:``,label:`Automatically select an Agent server`},...e.map(e=>({value:e.id,label:e.name_by_user||e.name||e.id}))];n&&!t&&r.push({value:n,label:`Unavailable Agent server: ${n}`});let i=[{name:`server`,selector:{select:{options:r,mode:`dropdown`}}},{name:`title`,selector:{text:{}}},...this._config.type.includes(`docker`)?[{name:`view_mode`,selector:{select:{options:[{value:`grid`,label:`Grid`},{value:`list`,label:`List`}],mode:`dropdown`}}}]:[],...this._config.type.includes(`server`)||this._config.type.includes(`dashboard`)?[{name:`show_system_info`,selector:{boolean:{}}}]:[]];return R`
      <div class="card-config">
        ${e.length===0?R`<ha-alert alert-type="info">No Unraid Management Agent server is available. Set up the integration to display its data.</ha-alert>`:B}
        <ha-form
          .hass=${this.hass}
          .schema=${i}
          .data=${{...this._config,server:n,title:this._config.title??``,...i.some(e=>e.name===`view_mode`)?{view_mode:this._config.view_mode??`grid`}:{},...i.some(e=>e.name===`show_system_info`)?{show_system_info:this._config.show_system_info!==!1}:{}}}
          .computeLabel=${this._computeLabel}
          .computeHelper=${this._computeHelper}
          @value-changed=${this._valueChanged}
        ></ha-form>
      </div>
    `}},oo=class extends Z{},so=class extends Z{},co=class extends Z{},lo=class extends Z{},uo=class extends Z{},es=class extends Z{},ts=class extends Z{},ns=class extends Z{},rs=class extends Z{},is=class extends Z{},as=class extends Z{},os=class extends Z{},ss=class extends Z{},cs=class extends Z{},ls=class extends Z{};function us(e,t){if(!customElements.get(e))try{customElements.define(e,t)}catch(n){if(n instanceof Error&&(n.name===`NotSupportedError`||n.message.includes(`already been registered`))){class n extends t{}customElements.define(e,n)}else throw n}}function Q(e){us(e.tag,e.card),us(e.editorTag,e.editor),window.customCards??=[],window.customCards.some(t=>t.type===e.tag)||window.customCards.push({type:e.tag,name:e.name.replace(/^Unraid /,`Unraid Management Agent `),description:e.description,preview:!0,documentationURL:`https://github.com/tinkerologie/ha-unraid-management-agent`})}function ds(e){if(e.spin_state!==void 0)return e.spin_state===`active`;if(e.spinning!==void 0)return!!e.spinning;if(e.standby!==void 0)return!e.standby}function ec(e){let t=typeof e==`number`?e:parseFloat(String(e));return isNaN(t)?void 0:t}function tc(e){let t=e.toLowerCase().trim();return t===`on`||t.startsWith(`fail`)?`error`:[`unknown`,`unavailable`,`none`,``].includes(t)?`unknown`:`healthy`}function nc(e,t){let n=e.trim(),r=n.match(/^(?:.*?\s+)?(?:Disk\s+)?([a-zA-Z0-9_-]+)(?:\s+(?:usage|health|temperature|temp|spin|errors))?$/i);if(r&&r[1]){let e=r[1],t=e.match(/^disk[_\s]?(\d+)$/i);if(t)return`Disk ${t[1]}`;if(/^\d+$/.test(e))return`Disk ${e}`;if(e.toLowerCase()===`parity`)return`Parity`;let n=e.match(/^parity[_\s]?(\d+)$/i);return n?`Parity ${n[1]}`:e.toLowerCase()===`cache`?`Cache`:e.toLowerCase().startsWith(`cache_`)?`Cache (${e.slice(6).toUpperCase()})`:e.toLowerCase()===`boot`||e.toLowerCase()===`flash`?`Flash (Boot)`:e.replace(/\b\w/g,e=>e.toUpperCase())}return n||t}function rc(e){let t=(e.split(`.`)[1]||``).replace(/^.*?_disk_/,``).replace(/_usage$|_temperature$|_temp$|_errors$|_health$|_spin$/,``).toLowerCase().replace(/_/g,``),n=t.match(/^(?:disk)?(\d+)$/);return n?`disk${n[1]}`:t}function ic(e,t){let n=e.trim(),r=n.match(/^(?:.*?\s+)?Share\s+(.+?)(?:\s+(?:storage\s+)?usage)?$/i);return r&&r[1]?r[1].trim():(n=n.replace(/\s+(?:storage\s+)?usage$/i,``).replace(/_usage$/i,``).replace(/\s+share$/i,``).replace(/_share$/i,``).trim())||t}Q({tag:`unraid-management-agent-server-card`,editorTag:at,card:class extends X{static editorTag=at;formatUptime(e){if(!e)return`Unknown`;let t=e.trim(),n=0;if(/^\d+(\.\d+)?$/.test(t))n=Math.floor(Number(t));else{let t=new Date(e);if(!isNaN(t.getTime()))n=Math.max(0,Math.floor((Date.now()-t.getTime())/1e3));else return e}let r=Math.floor(n/86400),i=Math.floor(n%86400/3600),a=Math.floor(n%3600/60);return r>0?`${r}d ${i}h`:i>0?`${i}h ${a}m`:`${a}m`}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getEntity(`cpu_usage`),r=this.getEntity(`ram_usage`),i=this.getEntity(`array_usage`),a=this.getEntity(`array_state`),o=this.getEntity(`array_started`,`binary_sensor`),s=this.getEntity(`system_temperature`)||this.getEntity(`temperature_average`)||this.getEntity(`cpu_temperature`),c=this.getEntity(`cpu_power`),l=this.getEntity(`uptime`),u=this.getEntity(`notifications_unread_alert`),d=this.getEntity(`network_interface_ip`),f=this.getEntity(`safe_mode`,`binary_sensor`),p=this.getEntity(`config_problem`,`binary_sensor`),m=this.getEntity(`array_degraded`,`binary_sensor`),h=Math.round(Number(n?.state)||0),g=Math.round(Number(r?.state)||0),_=Math.round(Number(i?.state)||0),v=a?.state?.toLowerCase().trim(),y=o?o.state===`on`:v===`started`||v===`normal`,b=Number(u?.state)||0,x=f?.state?.toLowerCase().trim()===`on`,S=p?.state?.toLowerCase().trim()===`on`,C=m?.state?.toLowerCase().trim()===`on`,w=typeof p?.attributes?.config_error==`string`?p.attributes.config_error.trim():``,T=typeof f?.attributes?.start_mode==`string`&&f.attributes.start_mode.trim()||typeof p?.attributes?.start_mode==`string`&&p.attributes.start_mode.trim()||``,E=[];S&&E.push(w?`Config Error (${w})`:`Config Error`),C&&E.push(`Array Degraded`),x&&E.push(`Safe Mode`),b>0&&E.push(`${b} Active Alerts`);let D=E.length>0?E.join(` • `):`Normal • Healthy`,O=S||C||b>0?`var(--unraid-error)`:x?`var(--unraid-warning)`:`var(--unraid-online)`,k=S?p:C?m:x?f:u,A=n?.attributes?.cpu_model||(e?.model??`Multi-Core CPU`),ee=r?.attributes?.used||``,j=r?.attributes?.total||``,M=i?.attributes?.capacity_used||``,N=i?.attributes?.capacity_total||``,te=this.getNetworkInterfaces(),P=te.length>0?te[0]:void 0,F=P?.speed?.state||P?.link?.attributes?.speed_mbps||P?.rx?.attributes?.network_speed,ne=F==null?void 0:Number(F),I=ne?to(ne,this.hass?.locale):``,L=Y(s?.state,this.hass?.locale),re=Y(c?.state,this.hass?.locale),ie=no(P?.rx,this.hass?.locale),ae=no(P?.tx,this.hass?.locale),z=ie===`--`?``:ie,oe=ae===`--`?``:ae,V=z&&oe?`↓ ${z} • ↑ ${oe}`:I||`Active`,H=this.getBootDiskEntity(),U=H?.attributes,se=U?.used||U?.used_size||U?.fs_used,W=U?.total||U?.total_size||U?.fs_size,ce=U?.device||U?.vendor,le=se&&W?`Flash (${se} / ${W})`:ce?`Flash (${ce})`:`Flash (USB)`,ue=U?.filesystem?`Device: ${ce||`USB`} • FS: ${U.filesystem}`:`USB Flash Boot Drive`,de=R`
      <span class="badge ${y?`badge-online`:`badge-error`}">
        <span class="pulse-dot"></span>
        <span>Array ${a?.state||(y?`Started`:`Stopped`)}</span>
      </span>
      ${C?R`
            <span class="badge badge-error" title="Array has degraded disks">
              ${q(K,13)}
              <span>Array Degraded</span>
            </span>
          `:B}
      ${x?R`
            <span
              class="badge badge-warning"
              title=${T?`Start mode: ${T}`:`Server booted in Safe Mode`}
            >
              ${q(ci,13)}
              <span>Safe Mode</span>
            </span>
          `:B}
      ${S?R`
            <span
              class="badge badge-error"
              title=${w?`Config error: ${w}`:`Unraid configuration problem`}
            >
              ${q(K,13)}
              <span>Config Error</span>
            </span>
          `:B}
      ${b>0?R`
            <span class="badge badge-error">
              ${q(K,13)}
              <span>${b}</span>
            </span>
          `:B}
    `;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`${e?.model||`Unraid OS`} • Up ${this.formatUptime(l?.state)}`,oi,de)}
        <div class="rings-grid">
          <button
            type="button"
            ?disabled=${!n}
            class="interactive ring-card"
            @click=${()=>n&&this.openMoreInfo(n.entity_id)}
            title="Click to view CPU details"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${h}; --ring-color: ${h>80?`var(--unraid-error)`:h>50?`var(--unraid-warning)`:`var(--unraid-online)`}"
            >
              <span class="ring-content ltr-value">${h}%</span>
            </span>
            <span class="ring-label">CPU Load</span>
            <span class="ring-subtext">
              ${L?`${L}°C`:``}${re?` • ${re}W`:``}
            </span>
          </button>
          <button
            type="button"
            ?disabled=${!r}
            class="interactive ring-card"
            @click=${()=>r&&this.openMoreInfo(r.entity_id)}
            title="Click to view Memory details"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${g}; --ring-color: ${g>85?`var(--unraid-error)`:`var(--unraid-info)`}"
            >
              <span class="ring-content ltr-value">${g}%</span>
            </span>
            <span class="ring-label">Memory</span>
            <span class="ring-subtext">${ee&&j?`${ee} / ${j}`:`${g}% used`}</span>
          </button>
          <button
            type="button"
            ?disabled=${!i}
            class="interactive ring-card"
            @click=${()=>i&&this.openMoreInfo(i.entity_id)}
            title="Click to view Array storage details"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${_}; --ring-color: var(--unraid-accent)"
            >
              <span class="ring-content ltr-value">${_}%</span>
            </span>
            <span class="ring-label">Array Storage</span>
            <span class="ring-subtext">${M&&N?`${M} / ${N}`:`${_}% used`}</span>
          </button>
        </div>

        ${this.config.show_system_info===!1?B:R`
              <div class="divider"></div>
              <div class="detail-grid">
                <div class="detail-item">
                  <span class="detail-label">Processor</span>
                  <span class="detail-val" title="${A}">${A}</span>
                </div>
                <div class="detail-item">
                  <span class="detail-label">OS Version</span>
                  <span class="detail-val ltr-value">${e?.sw_version||`Unraid OS`}</span>
                </div>
                <button
                  type="button"
                  ?disabled=${!l}
                  class="interactive detail-item"
                  @click=${()=>l&&this.openMoreInfo(l.entity_id)}
                  title="Click to view Uptime details"
                >
                  <span class="detail-label">System Uptime</span>
                  <span class="detail-val">${this.formatUptime(l?.state)}</span>
                </button>
                <button
                  type="button"
                  ?disabled=${!(P?.rx||d)}
                  class="interactive detail-item"
                  @click=${()=>P?.rx?this.openMoreInfo(P.rx.entity_id):d&&this.openMoreInfo(d.entity_id)}
                  title="Click to view Network details"
                >
                  <span class="detail-label">Primary Network</span>
                  <span class="detail-val ltr-value" title="${P?`${P.name} • ${I}`:`Connected`}">
                    ${P?`${P.name}: `:``}${P?.ip?.state||d?.state||`Connected`}
                  </span>
                </button>
                <button
                  type="button"
                  ?disabled=${!(P?.rx||P?.speed)}
                  class="interactive detail-item"
                  @click=${()=>P?.rx?this.openMoreInfo(P.rx.entity_id):P?.speed&&this.openMoreInfo(P.speed.entity_id)}
                  title="Click to view Network traffic details"
                >
                  <span class="detail-label">Network Traffic</span>
                  <span class="detail-val ltr-value" title="${I?`Link Speed: ${I}`:`Network Speed`}">${V}</span>
                </button>
                <button
                  type="button"
                  ?disabled=${!H}
                  class="interactive detail-item"
                  @click=${()=>H&&this.openMoreInfo(H.entity_id)}
                  title="Click to view Boot device details"
                >
                  <span class="detail-label">Boot Device</span>
                  <span class="detail-val" title="${ue}">${le}</span>
                </button>
                <button
                  type="button"
                  data-health-summary
                  ?disabled=${!k}
                  class="interactive detail-item"
                  @click=${()=>k&&this.openMoreInfo(k.entity_id)}
                  title="Click to view System Health details"
                >
                  <span class="detail-label">System Health</span>
                  <span class="detail-val" style="color: ${O}">
                    ${D}
                  </span>
                </button>
              </div>
            `}
      </div>
      </ha-card>
    `}},editor:oo,name:`Unraid Server Overview Card`,description:`Server metrics, CPU/RAM ring gauges, and hardware health.`}),Q({tag:`unraid-management-agent-storage-card`,editorTag:ot,card:class extends X{static editorTag=ot;getDisks(){let e=this.getEntities(`disk_usage`),t=this.getEntities(`disk_health`),n=this.getEntities(`disk_temperature`),r=this.getEntities(`disk_error_count`),i=this.getEntities(`disk_spin`,`switch`),a=new Map;for(let t of e){let e=rc(t.entity_id),n=nc(this.entityName(t,t.attributes.friendly_name||e),e),r=n.toLowerCase().includes(`parity`),i=n.toLowerCase().includes(`cache`)||n.toLowerCase().includes(`pool`),o=n.toLowerCase().includes(`boot`)||n.toLowerCase().includes(`flash`),s=ds(t.attributes)??!1,c=t.attributes.temperature_celsius??t.attributes.temperature,l=Number(t.attributes.num_errors??0),u=t.attributes.status||`DISK_OK`;a.set(e,{id:e,name:n,isParity:r,isCache:i,isBoot:o,usagePct:Math.round(Number(t.state)||0),temp:c==null?`*`:`${c}°C`,tempNum:typeof c==`number`?c:void 0,errors:l,health:`healthy`,statusText:u,isSpinning:s,freeSpace:t.attributes.free,totalSpace:t.attributes.total})}for(let e of t){let t=rc(e.entity_id);if(a.has(t)||/^disk_np/i.test(e.state)||t.includes(`disabled`)||t.includes(`missing`)||t.includes(`invalid`))continue;let n=nc(this.entityName(e,e.attributes.friendly_name||t),t),r=n.toLowerCase().includes(`parity`),i=n.toLowerCase().includes(`cache`),o=n.toLowerCase().includes(`boot`),s=ds(e.attributes)??!1,c=ec(e.attributes.temperature),l=e.attributes.status||`DISK_OK`;a.set(t,{id:t,name:n,isParity:r,isCache:i,isBoot:o,usagePct:0,temp:c==null?`*`:`${c}°C`,tempNum:typeof c==`number`?c:void 0,errors:0,health:tc(e.state),statusText:l,isSpinning:s})}for(let e of n){let t=rc(e.entity_id),n=a.get(t);n&&e.state!==`unavailable`&&e.state!==`unknown`&&(n.temp=`${e.state}°C`,n.tempNum=parseFloat(e.state))}for(let e of r){let t=rc(e.entity_id),n=a.get(t);if(n){let t=Number(e.state);isNaN(t)||(n.errors=t)}}for(let e of i){let t=rc(e.entity_id),n=a.get(t);n&&(n.isSpinning=e.state===`on`,n.spinEntityId=e.entity_id)}for(let e of t){let t=rc(e.entity_id),n=a.get(t);if(n){e.attributes.status&&(n.statusText=e.attributes.status),n.isSpinning=ds(e.attributes)??n.isSpinning;let t=ec(e.attributes.temperature);t!==void 0&&n.temp===`*`&&(n.temp=`${t}°C`,n.tempNum=t),n.health=tc(e.state)}}for(let e of a.values()){let t=(e.statusText||``).toUpperCase(),n=t.includes(`ERR`)||t.includes(`WRONG`)||t.includes(`INVALID`)||t.includes(`DSBL`)||t.includes(`FAIL`);e.health===`error`||n||e.errors>=10?e.health=`error`:e.errors>0||e.tempNum!==void 0&&e.tempNum>45?e.health=`warning`:e.health!==`unknown`&&(e.health=`healthy`)}return Array.from(a.values()).sort((e,t)=>e.isParity===t.isParity?e.isBoot===t.isBoot?e.isCache===t.isCache?e.name.localeCompare(t.name,void 0,{numeric:!0}):e.isCache?1:-1:e.isBoot?1:-1:e.isParity?-1:1)}isUsable(e){if(!e||!e.state)return!1;let t=e.state.toLowerCase().trim();return t!==`unavailable`&&t!==`unknown`&&t!==`none`&&t!==`--`}getParityViewState(){let e=this.getEntity(`parity_valid`,`binary_sensor`),t=this.getEntity(`parity_check_running`,`binary_sensor`),n=this.getEntity(`parity_status`,`binary_sensor`)??this.getEntity(`parity_status`),r=this.getEntity(`parity_progress`),i=`unknown`;if(this.isUsable(e)){let t=e.state.toLowerCase().trim();t===`off`?i=`valid`:t===`on`&&(i=`invalid`)}else if(this.isUsable(n)){let e=n.state.toLowerCase().trim();if(e===`off`)i=`valid`;else if(e===`on`){let e=String(n.attributes?.status??``).toLowerCase().trim();e!==`running`&&e!==`paused`&&(i=`invalid`)}}let a=`unknown`;if(this.isUsable(t)){let e=t.state.toLowerCase().trim();e===`off`?a=`idle`:e===`on`&&(a=String(t.attributes?.status??``).toLowerCase().trim()===`paused`?`paused`:`running`)}else if(this.isUsable(n)){let e=String(n.attributes?.status??``).toLowerCase().trim();e===`running`?a=`running`:e===`paused`?a=`paused`:n.state.toLowerCase().trim()===`off`&&(a=`idle`)}let o=0;if(this.isUsable(r)){let e=Number(r.state);isNaN(e)||(o=Math.round(e))}return{validity:i,activity:a,progressPct:o}}render(){let e=this.getEntity(`array_usage`),t=this.getEntity(`array_degraded`,`binary_sensor`),n=this.getEntity(`parity_check`,`switch`),r=this.getEntity(`last_parity_check_date`)||this.getEntity(`last_parity_check`),i=this.getEntity(`last_parity_check_errors`),a=Math.round(Number(e?.state)||0),o=e?.attributes?.capacity_used||``,s=e?.attributes?.capacity_total||``,c=e?.attributes?.capacity_free||``,l=this.isUsable(t)&&t.state.toLowerCase().trim()===`on`,u=t?.attributes??e?.attributes??{},d=[];for(let[t,n]of[[`num_disabled_disks`,`disabled`],[`num_invalid_disks`,`invalid`],[`num_missing_disks`,`missing`],[`num_unmountable_disks`,`unmountable`]]){let r=Number(u[t]??e?.attributes?.[t]??0);Number.isFinite(r)&&r>0&&d.push(`${r} ${n}`)}let f=typeof u.fs_state==`string`&&u.fs_state.trim()||typeof e?.attributes?.fs_state==`string`&&e.attributes.fs_state.trim()||``;f&&d.push(`FS: ${f}`);let p=d.join(` • `),{validity:m,activity:h,progressPct:g}=this.getParityViewState(),_=h===`running`||h===`paused`,v=`badge-standby`,y=`Parity Status Unknown`,b=ci;m===`valid`?(v=`badge-online`,y=`Parity Valid`,b=li):m===`invalid`&&(v=`badge-warning`,y=`Parity Check Needed`,b=ci);let x=this.getDisks(),S=R`
      ${l?R`
            <span class="badge badge-error">
              ${q(K,13)}
              <span>Array Degraded</span>
            </span>
          `:B}
      <span class="badge ${v}">
        ${q(b,13)}
        <span>${y}</span>
      </span>
    `,C;C=h===`running`?`Parity Check In Progress (${g}%)`:h===`paused`?`Parity Check Paused (${g}%)`:m===`valid`?`Parity Status: Valid`:m===`invalid`?`Parity Status: Check Needed`:`Parity Status: Unknown`;let w=m===`valid`||_?er:K,T=m===`valid`||_?`var(--unraid-online)`:`var(--unraid-warning)`,E=this.isUsable(r),D=Number(i?.state),O=this.isUsable(i)&&!isNaN(D)&&D>0,k=``;if(E){let e=r.attributes?.result&&r.attributes.result!==`Completed`?` (${r.attributes.result})`:``;k=`Last check: ${io(r.state,this.hass?.locale,this.hass?.config?.time_zone)}${e}`}else m===`valid`&&(k=`Parity healthy`);let A=O?` • ${i.state} errors`:``,ee=!!(k||A);return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(this.config.title||`Storage Array & Disks`,`${o||`${a}%`} used of ${s||`Array`}${c?` (${c} Free)`:``}`,ur,S)}
        <div style="display: flex; flex-direction: column; gap: var(--ha-space-1, 4px);">
          <div style="display: flex; justify-content: space-between; font-size: var(--ha-font-size-s, 12px); font-weight: var(--ha-font-weight-bold, 700);">
            <span>Array Capacity</span>
            <span>${a}%</span>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" style="width: ${a}%;"></div>
          </div>
        </div>
        ${l?R`
              <button
                type="button"
                data-health-alert="array_degraded"
                class="interactive list-row"
                style="width: 100%; text-align: left; background: color-mix(in srgb, var(--unraid-error) 10%, transparent); border: 1px solid color-mix(in srgb, var(--unraid-error) 25%, transparent);"
                @click=${()=>t&&this.openMoreInfo(t.entity_id)}
                title="Click to inspect array degradation details"
              >
                <div class="row-left">
                  <div style="color: var(--unraid-error)">
                    ${q(K,18)}
                  </div>
                  <div style="display: flex; flex-direction: column; min-width: 0;">
                    <span style="font-weight: var(--ha-font-weight-bold, 700); font-size: var(--ha-font-size-s, 12px); color: var(--unraid-error);">
                      Array Degraded
                    </span>
                    ${p?R`
                          <span style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">
                            ${p}
                          </span>
                        `:B}
                  </div>
                </div>
              </button>
            `:B}
        <div class="list-row" style="background: color-mix(in srgb, var(--unraid-text) 5%, transparent);">
          <div class="row-left">
            <div style="color: ${T}">
              ${q(w,18)}
            </div>
            <div style="display: flex; flex-direction: column; min-width: 0;">
              <span style="font-weight: var(--ha-font-weight-bold, 700); font-size: var(--ha-font-size-s, 12px);">
                ${C}
              </span>
              ${ee?R`
                    <span style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">
                      ${k}${A}
                    </span>
                  `:B}
            </div>
          </div>
          <div class="row-right">
            ${n?R`
                  <button
                    class="btn ${_?`btn`:`btn-primary`}"
                    @click=${()=>this.toggleEntity(n.entity_id)}
                  >
                    ${q(_?ui:ri,14)}
                    <span>${_?`Cancel`:`Check Now`}</span>
                  </button>
                `:B}
          </div>
        </div>
        <div class="item-list">
          ${x.length>0?x.map(e=>{let t=e.tempNum??parseFloat(e.temp),n=e.isSpinning&&!isNaN(t)&&e.temp!==`*`&&e.temp!==`unavailable`,r=n?t>45?`var(--unraid-error)`:t>36?`var(--unraid-warning)`:`var(--unraid-online)`:`var(--unraid-standby)`,i=n?`${J(Math.round(t),this.hass?.locale)}°C`:`--`,a=e.health===`unknown`?R`
                      <span
                        class="badge badge-standby"
                        style="font-size: var(--ha-font-size-s, 12px);"
                        title="SMART status can't be read, usually because the disk is spun down"
                      >
                        <span>Unknown</span>
                      </span>
                    `:e.health===`healthy`?R`
                      <span class="badge badge-online" style="font-size: var(--ha-font-size-s, 12px); gap: var(--ha-space-1, 4px);">
                        ${q(er,11)}
                        <span>Healthy</span>
                      </span>
                    `:e.health===`warning`?R`
                      <span class="badge badge-warning" style="font-size: var(--ha-font-size-s, 12px); gap: var(--ha-space-1, 4px);">
                        ${q(K,11)}
                        <span>Warning${e.errors>0?` (${e.errors})`:``}</span>
                      </span>
                    `:R`
                      <span class="badge badge-error" style="font-size: var(--ha-font-size-s, 12px); gap: var(--ha-space-1, 4px);">
                        ${q(K,11)}
                        <span>Error${e.errors>0?` (${e.errors})`:``}</span>
                      </span>
                    `;return R`
                  <div class="list-row">
                    <div class="row-left">
                      ${e.isBoot?R`
                            <span
                              class="badge badge-online"
                              style="font-size: var(--ha-font-size-s, 12px); gap: var(--ha-space-1, 4px); min-width: 60px; justify-content: center;"
                              title="USB Flash Boot Drive"
                            >
                              ${q(ea,11)}
                              <span>Flash</span>
                            </span>
                          `:e.spinEntityId?R`
                            <button
                              class="badge ${e.isSpinning?`badge-online`:`badge-standby`}"
                              style="cursor: pointer; border: none;"
                              title="Click to spin ${e.isSpinning?`down`:`up`}"
                              @click=${()=>this.toggleEntity(e.spinEntityId)}
                            >
                              <span class="status-dot ${e.isSpinning?`online`:`offline`}"></span>
                              <span>${e.isSpinning?`Active`:`Standby`}</span>
                            </button>
                          `:R`
                            <span class="badge ${e.isSpinning?`badge-online`:`badge-standby`}">
                              <span>${e.isSpinning?`Active`:`Standby`}</span>
                            </span>
                          `}

                      <span style="font-weight: var(--ha-font-weight-bold, 700); min-width: 0; flex: 1 1 75px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                        ${e.name}
                      </span>
                    </div>

                    <div class="row-right">
                      <span
                        class="badge"
                        style="color: ${e.isBoot?`var(--unraid-subtext)`:r}; background: color-mix(in srgb, ${e.isBoot?`var(--unraid-subtext)`:r} 12%, transparent); min-width: 44px; justify-content: center;"
                        title="${e.isBoot?`USB Flash Drive`:e.isSpinning?`Temperature: ${i}`:`Disk is in standby`}"
                      >
                        ${e.isBoot?`--`:i}
                      </span>
                      ${a}
                      <div style="display: flex; align-items: center; gap: var(--ha-space-2, 8px); flex: 1 1 85px; min-width: 0;">
                        ${e.isParity?R`
                              <span class="ltr-value" style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-online); font-weight: var(--ha-font-weight-medium, 500); font-family: var(--ha-font-family-code, monospace);">
                                Parity
                              </span>
                            `:R`
                              <div class="progress-bar" style="height: 4px; flex: 1;">
                                <div
                                  class="progress-fill"
                                  style="width: ${e.usagePct}%; background: ${e.isBoot?`var(--unraid-warning)`:e.isCache?`var(--unraid-info)`:`var(--unraid-accent)`};"
                                ></div>
                              </div>
                              <span class="ltr-value" style="font-size: var(--ha-font-size-s, 12px); font-family: var(--ha-font-family-code, monospace); color: var(--unraid-subtext);">
                                ${e.usagePct}%
                              </span>
                            `}
                      </div>
                    </div>
                  </div>
                `}):R`<div style="text-align: center; color: var(--unraid-subtext); font-size: var(--ha-font-size-s, 12px); padding: var(--ha-space-3, 12px);">No disk devices found</div>`}
        </div>
      </div>
      </ha-card>
    `}},editor:so,name:`Unraid Storage & Disks Card`,description:`Array capacity, parity checks, and interactive disk tray with spin state controls.`}),Q({tag:`unraid-management-agent-shares-card`,editorTag:ut,card:class extends X{static editorTag=ut;static properties={...X.properties,_searchQuery:{state:!0}};constructor(){super(),this._searchQuery=``}getShares(){let e=this.getEntities(`share_usage`),t=[];for(let n of e){let e=(n.entity_id.split(`.`)[1]||``).replace(/^.*?_share_/,``).replace(/_usage$/,``),r=ic(this.entityName(n,n.attributes.friendly_name||e),e),i=n.attributes.color||``,a=i===`green-on`,o=[`storage_used`,`storage_total`,`storage_free`].some(e=>e in n.attributes);t.push({id:e,name:r,entityId:n.entity_id,usagePct:Math.min(100,Math.max(0,Math.round(Number(n.state)||0))),used:o?n.attributes.storage_used||``:n.attributes.used_size||n.attributes.used||``,total:o?n.attributes.storage_total||``:n.attributes.total_size||n.attributes.total||``,free:o?n.attributes.storage_free||``:n.attributes.free_size||n.attributes.free||``,measuredUsed:o?n.attributes.used_size:void 0,isProtected:a,color:i,allocator:n.attributes.allocator})}return t.sort((e,t)=>e.name.localeCompare(t.name,void 0,{numeric:!0}))}_openMoreInfo(e){un(this,`hass-more-info`,{entityId:e})}render(){let e=this.getShares(),t=this._searchQuery?e.filter(e=>e.name.toLowerCase().includes(this._searchQuery.toLowerCase())):e,n=e.filter(e=>e.isProtected).length,r=e.length-n,i=R`
      <span class="badge ${r===0?`badge-online`:`badge-warning`}">
        ${q(r===0?li:ci,13)}
        <span>${n} Protected${r>0?` • ${r} Unprotected`:``}</span>
      </span>
    `;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(this.config.title||`User Shares`,`${e.length} configured shares`,lr,i)}
        ${e.length>4?R`
              <div style="margin-block-end: var(--ha-space-1, 4px);">
                <input
                  type="text"
                  placeholder="Filter shares..."
                  style="
                    width: 100%;
                    padding: var(--ha-space-2, 8px) var(--ha-space-2, 8px);
                    border-radius: var(--ha-border-radius-md, 8px);
                    border: 1px solid var(--unraid-border);
                    background: color-mix(in srgb, var(--unraid-text) 4%, transparent);
                    color: var(--unraid-text);
                    font-size: var(--ha-font-size-s, 12px);
                    box-sizing: border-box;
                  "
                  .value=${this._searchQuery}
                  @input=${e=>this._searchQuery=e.target.value}
                />
              </div>
            `:B}
        <div class="item-list">
          ${t.length>0?t.map(e=>{let t=e.usagePct>90?`var(--unraid-error)`:e.usagePct>75?`var(--unraid-warning)`:`var(--unraid-online)`;return R`
                  <button
                    type="button"
                    class="interactive list-row"
                    title="Click for details on ${e.name}"
                    @click=${()=>this._openMoreInfo(e.entityId)}
                  >
                    <span data-block class="row-left">
                      <span data-block
                        style="color: ${e.isProtected?`var(--unraid-accent)`:`var(--unraid-warning)`}; display: flex; align-items: center;"
                      >
                        ${q(lr,18)}
                      </span>

                      <span data-block style="display: flex; flex-direction: column; min-width: 0;">
                        <span data-block style="display: flex; align-items: center; gap: var(--ha-space-2, 8px);">
                          <span
                            style="font-weight: var(--ha-font-weight-bold, 700); font-size: var(--ha-font-size-s, 12px); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;"
                          >
                            ${e.name}
                          </span>
                          <span
                            class="badge badge-compact ${e.isProtected?`badge-online`:`badge-warning`}"
                            title="${e.isProtected?`Data protected on parity array`:`Data on pool / unprotected storage`}"
                          >
                            ${e.isProtected?`Protected`:`Unprotected`}
                          </span>
                        </span>

                        ${e.measuredUsed==null?B:R`<span class="share-data" style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">Share data: ${e.measuredUsed}</span>`}
                        ${e.used&&e.total?R`<span class="storage-usage" style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">Storage: ${e.used} / ${e.total}${e.free?` • ${e.free} free`:``}</span>`:B}
                      </span>
                    </span>

                    <span data-block class="row-right">
                      <span data-block title="Storage usage" style="display: flex; align-items: center; gap: var(--ha-space-2, 8px); width: 110px;">
                        <span data-block class="progress-bar" style="height: 6px; flex: 1;">
                          <span data-block
                            class="progress-fill"
                            style="width: ${e.usagePct}%; background: ${t};"
                          ></span>
                        </span>
                        <span
                          style="font-size: var(--ha-font-size-s, 12px); font-family: var(--ha-font-family-code, monospace); font-weight: var(--ha-font-weight-bold, 700); color: var(--unraid-text); min-width: 32px; text-align: end;"
                        >
                          ${e.usagePct}%
                        </span>
                      </span>
                    </span>
                  </button>
                `}):R`
                <div style="text-align: center; color: var(--unraid-subtext); font-size: var(--ha-font-size-s, 12px); padding: var(--ha-space-4, 16px);">
                  ${e.length===0?`No user shares found`:`No shares matching filter`}
                </div>
              `}
        </div>
      </div>
      </ha-card>
    `}},editor:co,name:`Unraid User Shares Card`,description:`User share storage utilization, capacity allocation, and parity protection status.`}),Q({tag:`unraid-management-agent-network-card`,editorTag:dt,card:class extends X{static editorTag=dt;isValidIp(e){return!!e&&![`unavailable`,`unknown`,`none`,`--`].includes(e.toLowerCase().trim())}formatSpeed(e){if(!e)return``;let t=e.toLowerCase().trim();if([`unavailable`,`unknown`,`none`,`--`].includes(t))return``;let n=Number(e);return isNaN(n)?e:to(n,this.hass?.locale)}handleMoreInfo(e){e&&un(this,`hass-more-info`,{entityId:e})}sanitizeHttpUrl(e){if(typeof e==`string`&&e.trim())try{let t=new URL(e);if(t.protocol===`http:`||t.protocol===`https:`)return t.toString()}catch{}}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getNetworkInterfaces(),r=this.getEntity(`network_access`),i=r?.attributes,a=this.sanitizeHttpUrl(i?.LAN_IPv4_ipv4)||this.sanitizeHttpUrl(r?.state),o=this.sanitizeHttpUrl(i?.FQDN_LAN_ipv4),s=n.filter(e=>e.link?.state===`on`||this.isValidIp(e.ip?.state)).length,c=R`
      <span class="badge ${s>0?`badge-online`:`badge-error`}">
        <span class="pulse-dot"></span>
        <span>${s} Connected</span>
      </span>
    `;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(this.config.title||`${t} Network`,`${e?.model||`Unraid`} • ${n.length} Interface${n.length===1?``:`s`}`,ti,c)}
        <div class="item-list">
          ${n.length>0?n.map(e=>{let t=e.link?.state===`on`||this.isValidIp(e.ip?.state),n=e.rx?.attributes?.network_ip,r=this.isValidIp(e.ip?.state)?e.ip.state:this.isValidIp(n)?n:`--`,i=e.ip?.attributes?.mac_address||e.link?.attributes?.mac_address||``,a=e.link?.attributes?.mtu||e.ip?.attributes?.mtu||void 0,o=e.speed?.state||e.link?.attributes?.speed_mbps||e.rx?.attributes?.network_speed,s=this.formatSpeed(o==null?void 0:String(o)),c=no(e.rx,this.hass?.locale),l=no(e.tx,this.hass?.locale),u=e.rx?.attributes?.total_received||``,d=e.tx?.attributes?.total_sent||``,f=e.ip?.entity_id||e.rx?.entity_id||e.link?.entity_id;return R`
                  <button
                    type="button"
                    class="interactive list-row network-row"
                    style="flex-direction: column; align-items: stretch; gap: var(--ha-space-2, 8px); padding: var(--ha-space-3, 12px) var(--ha-space-3, 12px);"
                    title="Click for details on ${e.name}"
                    @click=${()=>this.handleMoreInfo(f)}
                  >
                    <span data-block style="display: flex; flex-wrap: wrap; gap: var(--ha-space-1, 4px); align-items: center; justify-content: space-between;">
                      <span data-block class="row-left" style="gap: var(--ha-space-2, 8px);">
                        <span class="badge ${t?`badge-online`:`badge-error`}" style="min-width: 50px; justify-content: center;">
                          ${q(ar,13)}
                          <span class="ltr-value">${e.name}</span>
                        </span>
                        <span class="ltr-value" style="font-weight: var(--ha-font-weight-bold, 700); font-size: var(--ha-font-size-m, 14px);">
                          ${r}
                        </span>
                      </span>

                      <span data-block class="row-right" style="gap: var(--ha-space-2, 8px);">
                        ${s?R`
                              <span
                                class="badge ltr-value"
                                style="color: var(--unraid-info); background: color-mix(in srgb, var(--unraid-info) 12%, transparent); font-weight: var(--ha-font-weight-bold, 700); font-size: var(--ha-font-size-s, 12px);"
                              >
                                ${s}
                              </span>
                            `:B}
                        <span
                          class="badge ${t?`badge-online`:`badge-standby`}"
                          style="font-size: var(--ha-font-size-s, 12px);"
                        >
                          ${t?`Up`:`Down`}
                        </span>
                      </span>
                    </span>
                    <span data-block style="display: flex; flex-wrap: wrap; gap: var(--ha-space-1, 4px); align-items: center; justify-content: space-between; font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext); border-block-start: 1px solid var(--unraid-border); padding-block-start: var(--ha-space-2, 8px);">
                      <span data-block style="display: flex; align-items: center; gap: var(--ha-space-3, 12px);">
                        <span style="display: flex; align-items: center; gap: var(--ha-space-1, 4px);" title="${u?`Total Inbound: ${u}`:`Inbound Transfer Rate`}">
                          <span style="color: var(--unraid-online);">${q(ir,13)}</span>
                          <span class="ltr-value" style="font-family: var(--ha-font-family-code, monospace); font-weight: var(--ha-font-weight-medium, 500);">${c}</span>
                          ${u?R`<span class="ltr-value" style="opacity: 0.7; font-size: var(--ha-font-size-s, 12px);">(${u})</span>`:B}
                        </span>

                        <span style="display: flex; align-items: center; gap: var(--ha-space-1, 4px);" title="${d?`Total Outbound: ${d}`:`Outbound Transfer Rate`}">
                          <span style="color: var(--unraid-info);">${q(di,13)}</span>
                          <span class="ltr-value" style="font-family: var(--ha-font-family-code, monospace); font-weight: var(--ha-font-weight-medium, 500);">${l}</span>
                          ${d?R`<span class="ltr-value" style="opacity: 0.7; font-size: var(--ha-font-size-s, 12px);">(${d})</span>`:B}
                        </span>
                      </span>

                      <span data-block style="display: flex; align-items: center; gap: var(--ha-space-2, 8px); opacity: 0.8; font-size: var(--ha-font-size-s, 12px);">
                        ${a?R`<span class="ltr-value">MTU ${a}</span>`:B}
                        ${i?R`<span class="ltr-value" style="font-family: var(--ha-font-family-code, monospace);">${i}</span>`:B}
                      </span>
                    </span>
                  </button>
                `}):R`
                <div class="empty-state">
                  No network interfaces discovered for this server.
                </div>
              `}
        </div>

        ${a||o?R`
              <div class="divider"></div>
              <div class="detail-grid">
                ${a?R`
                      <div class="detail-item">
                        <span class="detail-label">LAN WebGUI</span>
                        <a
                          href="${a}"
                          target="_blank"
                          rel="noreferrer"
                          class="detail-val ltr-value"
                          style="color: var(--unraid-accent); text-decoration: none;"
                        >
                          ${a}
                        </a>
                      </div>
                    `:B}
                ${o?R`
                      <div class="detail-item">
                        <span class="detail-label">Remote Access URL</span>
                        <a
                          href="${o}"
                          target="_blank"
                          rel="noreferrer"
                          class="detail-val ltr-value"
                          style="color: var(--unraid-info); text-decoration: none;"
                        >
                          Connect FQDN
                        </a>
                      </div>
                    `:B}
              </div>
            `:B}
      </div>
      </ha-card>
    `}},editor:lo,name:`Unraid Network Card`,description:`Network interfaces, link speeds, live throughput, and IP addresses.`});var ac=e=>e??B,oc=`/api/unraid_management_agent/icon/`,sc=2048,cc=/[\s\u0000-\u001f\u007f\\]/,lc=/^(?:\.|%2e){1,2}$/i,uc=new class{limit;backoffMs;now;failures=new Map;constructor(e,t,n=()=>Date.now()){this.limit=e,this.backoffMs=t,this.now=n}get size(){return this.failures.size}isBlocked(e){let t=this.failures.get(e);return t===void 0?!1:this.now()<t||(this.failures.delete(e),!1)}markFailed(e){this.failures.delete(e),this.failures.set(e,this.now()+this.backoffMs),this.failures.size>this.limit&&this.failures.delete(this.failures.keys().next().value)}clear(){this.failures.clear()}}(200,3e5);function dc(e,t,n){let r=function(e){if(!(typeof e!=`string`||e.length===0||e.length>sc)&&!cc.test(e))return e.startsWith(`/`)?function(e){if(!e.startsWith(oc)||e.includes(`#`))return!1;let t=e.split(`?`,1)[0].slice(34).split(`/`);return t.length===3&&t.every(e=>e.length>0&&!lc.test(e))}(e)?e:void 0:function(e){if(!/^https?:\/\//i.test(e))return!1;let t;try{t=new URL(e)}catch{return!1}return(t.protocol===`http:`||t.protocol===`https:`)&&t.hostname.length>0&&t.username===``&&t.password===``}(e)?e:void 0}(t);if(!r||uc.isBlocked(r))return B;let i=n===`grid`?24:28;return R`<img
    class="resource-icon resource-icon-${n}"
    src=${r}
    alt=""
    width=${i}
    height=${i}
    loading="lazy"
    decoding="async"
    referrerpolicy=${ac(r.startsWith(`/`)?void 0:`no-referrer`)}
    @error=${()=>{uc.isBlocked(r)||(uc.markFailed(r),e.requestUpdate())}}
  />`}function el(e){if(typeof e==`number`&&Number.isFinite(e)&&e>0)return Math.trunc(e)}function tl(e){if(typeof e==`string`){let t=e.trim().toLowerCase();return t&&t!==`none`?t:void 0}if(e&&typeof e==`object`&&`status`in e){let t=e.status;if(typeof t==`string`){let e=t.trim().toLowerCase();return e&&e!==`none`?e:void 0}}}function $(e){let t=e.split(`.`)[1]||``;return t.replace(/^.*?_container_restart_/,``).replace(/^.*?_docker_container_restart_/,``).replace(/^.*?_container_autostart_/,``).replace(/^.*?_docker_container_autostart_/,``).replace(/^.*?_container_update_/,``).replace(/^.*?_docker_container_update_/,``).replace(/^.*?_docker_container_/,``).replace(/^.*?_container_switch_/,``).replace(/^docker_container_/,``).replace(/^container_switch_/,``).replace(/_tailscale_attention$/,``).replace(/_cpu$/,``).replace(/_memory_usage$/,``).replace(/_memory$/,``).replace(/_docker_container$/,``).replace(/_container_switch$/,``).replace(/^.*?_container_/,``)||t}function nl(e){let t=e.split(`.`)[1]||``;return t.replace(/^.*?_vm_reboot_/,``).replace(/^vm_reboot_/,``).replace(/^.*?_virtual_machine_status_/,``).replace(/^virtual_machine_status_/,``).replace(/^.*?_virtual_machine_/,``).replace(/^virtual_machine_/,``).replace(/_status$/,``).replace(/_virtual_machine$/,``)||t}Q({tag:`unraid-management-agent-docker-card`,editorTag:st,card:class extends X{static editorTag=st;static properties={...X.properties,_filter:{state:!0},_viewMode:{state:!0},_pendingAction:{state:!0},_busy:{state:!0},_error:{state:!0}};constructor(){super(),this._pendingAction=void 0,this._busy=!1,this._error=``,this._filter=`all`,this._viewMode=`grid`}willUpdate(e){super.willUpdate(e),e.has(`config`)&&this.config.view_mode&&e.get(`config`)?.view_mode!==this.config.view_mode&&(this._viewMode=this.config.view_mode)}updated(){let e=this.renderRoot.querySelector(`dialog`);this._pendingAction&&e&&!e.open?e.showModal():!this._pendingAction&&e?.open&&e.close()}handleToggle(e,t,n){this._error=``,t?this._pendingAction={entityId:e,name:n,action:`stop`}:this.runContainerAction(e,`start`)}requestRestart(e,t){this._error=``,this._pendingAction={entityId:e,name:t,action:`restart`}}async runContainerAction(e,t){if(this.hass&&!this._busy){if(!this.agentStates[e])this._pendingAction=void 0,this._error=`This container is no longer available from Unraid Management Agent.`;else{this._busy=!0,this._error=``;try{await this.hass.callService(t===`restart`?`button`:`switch`,t===`restart`?`press`:t===`start`?`turn_on`:`turn_off`,{entity_id:e}),this._pendingAction=void 0}catch{this._error=`The container action failed. Check the server connection and try again.`}finally{this._busy=!1}}}}renderConfirmation(){let e=`${this._pendingAction?.action===`restart`?`Restart`:`Stop`} container?`,t=R`
      <p>${this._pendingAction?.name} will be ${this._pendingAction?.action===`restart`?`restarted`:`stopped`}. Its services will be interrupted.</p>
      ${this._error?R`<p role="alert">${this._error}</p>`:B}
    `,n=R`
      <div class="dialog-actions" slot="footer">
        <button class="btn" autofocus ?disabled=${this._busy} @click=${()=>{this._pendingAction=void 0}}>Cancel</button>
        <button class="btn btn-danger" ?disabled=${this._busy} @click=${()=>{let e=this._pendingAction;e&&this.runContainerAction(e.entityId,e.action)}}>${this._busy?`Working…`:this._pendingAction?.action===`restart`?`Restart`:`Stop`}</button>
      </div>
    `;return customElements.get(`ha-dialog`)?R`<ha-dialog type="alert" width="small" .open=${!!this._pendingAction}
        .headerTitle=${e} .preventScrimClose=${this._busy}
        @closed=${()=>{this._pendingAction=void 0}}>${t}${n}</ha-dialog>`:R`<dialog aria-labelledby="container-action-title"
      @cancel=${e=>{this._busy?e.preventDefault():this._pendingAction=void 0}}
      @close=${()=>{this._pendingAction=void 0}}>
      <h2 id="container-action-title">${e}</h2>${t}${n}
    </dialog>`}getContainers(){let e=this.getEntities(`docker_container_autostart`,`switch`),t=new Set(e.map(e=>e.entity_id)),n=this.getEntities(`docker_container`,`switch`).filter(e=>!t.has(e.entity_id)),r=this.getEntities(`docker_container_restart`,`button`),i=this.getEntities(`container_cpu`),a=this.getEntities(`container_memory_usage`),o=this.getEntities(`docker_container_update`,`update`),s=this.getEntities(`docker_container_tailscale_attention`,`binary_sensor`),c=[],l=this.getActiveDevice(),u=[l?.name_by_user,l?.name].filter(e=>!!e);for(let t of n){let n=$(t.entity_id),l=this.entityName(t,t.attributes.friendly_name||n);for(let e of u){if(!l.toLowerCase().startsWith(`${e.toLowerCase()} `))continue;let t=l.slice(e.length).trimStart(),n=t.replace(/^(?:docker )?container\s+/i,``);n&&n!==t&&(l=n);break}let d=t.state===`on`,f=r.find(e=>$(e.entity_id)===n),p=e.find(e=>$(e.entity_id)===n),m=i.find(e=>$(e.entity_id)===n),h=a.find(e=>$(e.entity_id)===n),g=o.find(e=>$(e.entity_id)===n),_=s.find(e=>$(e.entity_id)===n),v=t.attributes,y=v.tailscale_enabled===!0||_!==void 0,b=typeof v.tailscale_online==`boolean`?v.tailscale_online:typeof _?.attributes.online==`boolean`?_.attributes.online:void 0,x=v.tailscale_needs_auth===!0||_?.attributes.needs_auth===!0,S=v.tailscale_key_expired===!0||_?.attributes.key_expired===!0,C=_?.state===`on`||x||S,w=x?`TS Auth`:S?`TS Key Expired`:C?`TS Attention`:void 0,T=el(v.auto_start_order)??el(p?.attributes.auto_start_order),E=el(v.auto_start_wait)??el(p?.attributes.auto_start_wait);c.push({id:n,name:l,isRunning:d,switchEntityId:t.entity_id,picture:t.attributes.entity_picture,restartEntityId:f?.entity_id,autostartEntityId:p?.entity_id,cpuPct:m?.state&&Number.isFinite(parseFloat(m.state))?parseFloat(m.state):void 0,memoryUsage:ro(h,this.hass?.locale,`B`),hasUpdate:g?.state===`on`,updateEntityId:g?.entity_id,tailscaleEnabled:y||void 0,tailscaleOnline:b,tailscaleAttention:C||void 0,tailscaleAttentionLabel:w,isOrphaned:v.is_orphaned===!0||void 0,healthStatus:tl(v.health),autoStartOrder:T,autoStartWait:E})}return c.sort((e,t)=>e.isRunning&&!t.isRunning?-1:!e.isRunning&&t.isRunning?1:e.name.localeCompare(t.name))}renderMetadataBadges(e,t=!1){let n=function(e,t){if(e!==void 0&&t!==void 0)return`#${e} · ${t}s`;if(e!==void 0)return`#${e}`;if(t!==void 0)return`Wait ${t}s`}(e.autoStartOrder,e.autoStartWait),r=e.healthStatus===`healthy`||e.healthStatus===`unhealthy`||e.healthStatus===`starting`;if(!e.tailscaleEnabled&&!e.isOrphaned&&!r&&!n)return B;let i=e.healthStatus===`healthy`?`badge-online`:e.healthStatus===`unhealthy`?`badge-error`:`badge-warning`,a=e.healthStatus===`healthy`?`Healthy`:e.healthStatus===`unhealthy`?`Unhealthy`:e.healthStatus===`starting`?`Starting`:``;return R`
      ${r?R`<span
            class="badge ${i} badge-compact"
            title=${`Container health: ${e.healthStatus}`}
          >${a}</span>`:B}
      ${e.tailscaleAttention?R`<span
            class="badge badge-error badge-compact"
            title="Tailscale requires attention"
          >${e.tailscaleAttentionLabel||`TS Attention`}</span>`:e.tailscaleEnabled?R`<span
              class="badge ${e.tailscaleOnline===!0?`badge-online`:`badge-standby`} badge-compact"
              title=${`Tailscale ${e.tailscaleOnline===!0?`online`:`enabled`}`}
            >${t?`TS`:`Tailscale`}</span>`:B}
      ${e.isOrphaned?R`<span
            class="badge badge-warning badge-compact"
            title="Orphaned container (no Unraid template)"
          >${t?`Orphan`:`Orphaned`}</span>`:B}
      ${n?R`<span
            class="badge badge-standby badge-compact"
            title=${`Autostart${e.autoStartOrder===void 0?``:` order #${e.autoStartOrder}`}${e.autoStartWait===void 0?``:` wait ${e.autoStartWait}s`}`}
          >${n}</span>`:B}
    `}render(){let e=this.getContainers(),t=e.filter(e=>e.isRunning).length,n=e.length-t,r=e.filter(e=>e.hasUpdate).length,i=e.filter(e=>e.tailscaleAttention).length,a=this.getEntity(`check_container_updates`,`button`),o=e.filter(e=>this._filter===`running`?e.isRunning:this._filter===`stopped`?!e.isRunning:this._filter!==`updates`||e.hasUpdate),s=R`
      <span class="badge ${t>0?`badge-online`:`badge-standby`}">
        ${t} Running
      </span>
      ${r>0?R`
            <span class="badge badge-warning">
              ${q(K,12)}
              <span>${r} Updates</span>
            </span>
          `:B}
      ${i>0?R`
            <span class="badge badge-error">
              ${q(K,12)}
              <span>${i} Tailscale</span>
            </span>
          `:B}
    `;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(this.config.title||`Docker Containers`,`Unraid Management Agent · ${t} running • ${n} stopped`,rr,s)}
        <div style="display: flex; align-items: center; justify-content: space-between; gap: var(--ha-space-2, 8px); flex-wrap: wrap;">
          <div role="group" aria-label="Container status" style="display: flex; gap: var(--ha-space-1, 4px); overflow-x: auto;">
            <button
              class="tab-btn ${this._filter===`all`?`active`:``}"
              aria-pressed=${this._filter===`all`}
              @click=${()=>this._filter=`all`}
            >
              All (${e.length})
            </button>
            <button
              class="tab-btn ${this._filter===`running`?`active`:``}"
              aria-pressed=${this._filter===`running`}
              @click=${()=>this._filter=`running`}
            >
              Running (${t})
            </button>
            <button
              class="tab-btn ${this._filter===`stopped`?`active`:``}"
              aria-pressed=${this._filter===`stopped`}
              @click=${()=>this._filter=`stopped`}
            >
              Stopped (${n})
            </button>
            ${r>0?R`
                  <button
                    class="tab-btn ${this._filter===`updates`?`active`:``}"
                    style="color: var(--unraid-warning);"
                    aria-pressed=${this._filter===`updates`}
              @click=${()=>this._filter=`updates`}
                  >
                    Updates (${r})
                  </button>
                `:B}
          </div>

          <div style="display: flex; align-items: center; gap: var(--ha-space-2, 8px);">
            ${a?R`
                  <button
                    class="btn"
                    title="Check for updates"
                    @click=${()=>this.pressButton(a.entity_id)}
                  >
                    Check Updates
                  </button>
                `:B}
            <button
              class="btn-icon"
              title="Toggle View Mode"
              aria-label=${this._viewMode===`grid`?`Switch to list view`:`Switch to grid view`}
              @click=${()=>this._viewMode=this._viewMode===`grid`?`list`:`grid`}
            >
              ${q(this._viewMode===`grid`?na:ta,18)}
            </button>
          </div>
        </div>
        ${this._error?R`<ha-alert alert-type="error" role="alert">${this._error}</ha-alert>`:B}
        ${this.renderConfirmation()}
        ${this._viewMode===`grid`?R`
              <div class="container-grid">
                ${o.map(e=>{let t=this.renderMetadataBadges(e,!0);return R`
                    <div
                      class="container-tile"
                      style="flex-wrap: wrap;"
                      role="group" aria-label=${e.name}
                    >
                      <div style="display: flex; align-items: center; gap: var(--ha-space-2, 8px); min-width: 0; flex: 1;">
                        <span class="status-dot ${e.isRunning?`online`:`offline`}"></span>
                        ${dc(this,e.picture,`grid`)}
                        <button class="tile-name btn" title=${e.name} aria-label=${`Show details for ${e.name}`}
                          @click=${()=>this.openMoreInfo(e.switchEntityId)}>${e.name}</button>
                      </div>
                      <div style="display: flex; align-items: center; gap: var(--ha-space-1, 4px);">
                        ${e.hasUpdate?R`<span style="color: var(--unraid-warning);">${q(K,14)}</span>`:B}
                        ${e.restartEntityId?R`
                              <button
                                class="btn-icon btn-compact"
                                title="Restart ${e.name}" aria-label=${`Restart ${e.name}`} ?disabled=${this._busy}
                                @click=${t=>{t.stopPropagation(),this.requestRestart(e.restartEntityId,e.name)}}
                              >
                                ${q(ai,14)}
                              </button>
                            `:B}
                        <button
                          class="btn-icon btn-compact"
                          style="color: ${e.isRunning?`var(--unraid-online)`:`var(--unraid-subtext)`};"
                          title="${e.isRunning?`Stop`:`Start`} ${e.name}"
                          aria-label=${`${e.isRunning?`Stop`:`Start`} ${e.name}`} ?disabled=${this._busy}
                          @click=${t=>{t.stopPropagation(),this.handleToggle(e.switchEntityId,e.isRunning,e.name)}}
                        >
                          ${q(ii,14)}
                        </button>
                      </div>
                      ${t===B?B:R`<div class="container-meta" style="display: flex; flex-wrap: wrap; gap: var(--ha-space-1, 4px); flex-basis: 100%;">${t}</div>`}
                    </div>
                  `})}
              </div>
            `:R`
              <div class="item-list">
                ${o.map(e=>R`
                    <div class="list-row">
                      <div class="row-left">
                        <span class="status-dot ${e.isRunning?`online`:`offline`}"></span>
                        ${dc(this,e.picture,`row`)}
                        <span style="font-weight: var(--ha-font-weight-bold, 700); min-width: 0; flex: 1 1 90px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                          ${e.name}
                        </span>
                        ${e.cpuPct===void 0?B:R`<span style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">${J(e.cpuPct,this.hass?.locale)}% CPU</span>`}
                        ${e.memoryUsage?R`<span style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">${e.memoryUsage}</span>`:B}
                        ${this.renderMetadataBadges(e)}
                      </div>
                      <div class="row-right">
                        ${e.hasUpdate?R`
                              <span class="badge badge-warning">Update Available</span>
                            `:B}
                        ${e.restartEntityId?R`
                              <button
                                class="btn btn-compact"
                                aria-label=${`Restart ${e.name}`} ?disabled=${this._busy}
                                @click=${()=>this.requestRestart(e.restartEntityId,e.name)}
                              >
                                ${q(ai,13)}
                                <span>Restart</span>
                              </button>
                            `:B}
                        <button
                          class="btn btn-compact ${e.isRunning?``:`btn-primary`}"
                          aria-label=${`${e.isRunning?`Stop`:`Start`} ${e.name}`} ?disabled=${this._busy}
                          @click=${()=>this.handleToggle(e.switchEntityId,e.isRunning,e.name)}
                        >
                          ${q(ii,13)}
                          <span>${e.isRunning?`Stop`:`Start`}</span>
                        </button>
                      </div>
                    </div>
                  `)}
              </div>
            `}
      </div>
      </ha-card>
    `}},editor:uo,name:`Unraid Docker Containers Card`,description:`Monitor, start, stop, restart, and update Docker containers in grid or list view.`}),Q({tag:`unraid-management-agent-ups-card`,editorTag:ct,card:class extends X{static editorTag=ct;render(){let e=this.getEntity(`ups_status`),t=this.getEntity(`ups_connected`,`binary_sensor`),n=this.getEntity(`ups_battery`),r=this.getEntity(`ups_load`),i=this.getEntity(`ups_runtime`),a=this.getEntity(`ups_power`),o=this.getEntity(`ups_output_voltage`),s=this.getEntity(`ups_battery_health`),c=this.getEntity(`ups_energy`),l=t?.state===`on`,u=!!(e&&e.state!==`unavailable`&&e.state!==`unknown`||l),d=e&&e.state!==`unavailable`&&e.state!==`unknown`?e.state:l?`Online`:e?.state||`Unavailable`,f=u&&(d.toLowerCase().includes(`online`)||l),p=u&&(d.toLowerCase().includes(`battery`)||d.toLowerCase().includes(`discharge`)),m=!u||d===`Unavailable`||d===`unavailable`,h=n&&n.state!==`unavailable`&&n.state!==`unknown`&&n?Math.round(Number(n.state)||0):null,g=r&&r.state!==`unavailable`&&r.state!==`unknown`&&r?Math.round(Number(r.state)||0):null,_=!!(a&&a.state!==`unavailable`&&a.state!==`unknown`),v=this.hass?.locale,y=_&&a?`${Y(a.state,v)} W`:null,b=function(e,t){if(!e||e===`unavailable`||e===`unknown`)return null;let n=e.trim();if(!n)return null;if(/[a-zA-Z]/.test(n))return n.replace(/(\b(?:minute|minutes|hour|hours|sec|second|seconds|min|mins)\b.*)\s+min$/i,`$1`);let r=Number(n);if(Number.isFinite(r)){let e=typeof t?.unit_of_measurement==`string`?t.unit_of_measurement.toLowerCase():``,n=r;n=Math.round(e===`s`||e===`sec`||e===`seconds`?r/60:r);let i=Math.floor(n/60),a=n%60;return i>0?a>0?`${i} hour${i>1?`s`:``} ${a} minute${a>1?`s`:``}`:`${i} hour${i>1?`s`:``}`:`${a} minute${a===1?``:`s`}`}return n}(i?.state,i?.attributes),x=!!(o&&o.state!==`unavailable`&&o.state!==`unknown`),S=x&&o?`${Y(o.state,v)} V`:null,C=!!(c&&c.state!==`unavailable`&&c.state!==`unknown`),w=C&&c?`${Y(c.state,v)} ${c.attributes?.unit_of_measurement||`kWh`}`:null,T=!!(s&&s.state!==`unavailable`&&s.state!==`unknown`),E=n?.attributes?.ups_status||e?.attributes?.ups_status||(f?`Normal`:l?`Online`:null),D=T&&s?s.state:E,O=R`
      <span class="badge ${m?`badge-standby`:f?`badge-online`:p?`badge-warning`:`badge-error`}">
        ${m?B:R`<span class="pulse-dot"></span>`}
        <span>${m?`Unavailable`:d}</span>
      </span>
    `;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(this.config.title||`UPS Power & Battery`,e?.attributes?.model||`Uninterruptible Power Supply`,cr,O)}
        <div class="rings-grid ups-rings">
          <button
            type="button"
            ?disabled=${!n}
            class="interactive ring-card"
            @click=${()=>n&&this.openMoreInfo(n.entity_id)}
            title="Click to view Battery details"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${h??0}; --ring-color: ${h===null?`var(--unraid-border)`:h<20?`var(--unraid-error)`:h<50?`var(--unraid-warning)`:`var(--unraid-online)`}"
            >
              <span class="ring-content ltr-value">${h===null?`—`:`${h}%`}</span>
            </span>
            <span class="ring-label">Battery Level</span>
            <span class="ring-subtext">${b?`${b} left`:h===null?`No Data`:`Healthy`}</span>
          </button>
          <button
            type="button"
            ?disabled=${!r}
            class="interactive ring-card"
            @click=${()=>r&&this.openMoreInfo(r.entity_id)}
            title="Click to view Load details"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${g??0}; --ring-color: ${g===null?`var(--unraid-border)`:g>80?`var(--unraid-error)`:g>50?`var(--unraid-warning)`:`var(--unraid-info)`}"
            >
              <span class="ring-content ltr-value">${g===null?`—`:`${g}%`}</span>
            </span>
            <span class="ring-label">UPS Load</span>
            <span class="ring-subtext">${y||(g===null?`No Data`:`${g}% capacity`)}</span>
          </button>
        </div>

        <div class="divider"></div>
        <div class="detail-grid">
          <button
            type="button"
            ?disabled=${!i}
            class="interactive detail-item"
            @click=${()=>i&&this.openMoreInfo(i.entity_id)}
            title="Click to view Runtime details"
          >
            <span class="detail-label">Runtime Remaining</span>
            <span class="detail-val">${b||`—`}</span>
          </button>
          <button
            type="button"
            ?disabled=${!a}
            class="interactive detail-item"
            @click=${()=>a&&this.openMoreInfo(a.entity_id)}
            title="Click to view Power details"
          >
            <span class="detail-label">Power Consumption</span>
            <span class="detail-val">${y||`—`}</span>
          </button>
          <button
            type="button"
            ?disabled=${!(o||c)}
            class="interactive detail-item"
            @click=${()=>{let e=o||c;e&&this.openMoreInfo(e.entity_id)}}
            title="${o?`Click to view Voltage details`:`Click to view Energy details`}"
          >
            <span class="detail-label">${x?`Output Voltage`:C?`Energy Consumed`:`Output Voltage`}</span>
            <span class="detail-val">${S||w||`—`}</span>
          </button>
          <button
            type="button"
            ?disabled=${!(s||n)}
            class="interactive detail-item"
            @click=${()=>{let e=s||n;e&&this.openMoreInfo(e.entity_id)}}
            title="Click to view Battery Health details"
          >
            <span class="detail-label">Battery Health</span>
            <span class="detail-val" style="${D&&!D.toLowerCase().includes(`fail`)?`color: var(--unraid-online);`:``}">${D||`—`}</span>
          </button>
        </div>
      </div>
      </ha-card>
    `}},editor:es,name:`Unraid Power & UPS Card`,description:`Monitor UPS battery level, power draw in Watts, load %, and estimated runtime.`}),Q({tag:`unraid-management-agent-vm-card`,editorTag:lt,card:class extends X{static editorTag=lt;handleToggle(e,t,n){(!t||confirm(`Are you sure you want to shut down virtual machine "${n}"?`))&&this.toggleEntity(e)}getVms(){let e=this.getEntities(`virtual_machine`,`switch`),t=this.getEntities(`virtual_machine_status`,`sensor`),n=this.getEntities(`vm_reboot`,`button`),r=[];for(let i of e){let e=nl(i.entity_id),a=this.entityName(i,i.attributes.friendly_name||e),o=i.state===`on`,s=t.find(t=>nl(t.entity_id)===e)?.state||(o?`running`:`shut off`),c=n.find(t=>nl(t.entity_id)===e);r.push({id:e,name:a,isRunning:o,status:s,switchEntityId:i.entity_id,picture:i.attributes.entity_picture,rebootEntityId:c?.entity_id})}return r.sort((e,t)=>e.isRunning&&!t.isRunning?-1:!e.isRunning&&t.isRunning?1:e.name.localeCompare(t.name))}render(){let e=this.getVms(),t=e.filter(e=>e.isRunning).length,n=R`
      <span class="badge ${t>0?`badge-online`:`badge-standby`}">
        ${t} Running
      </span>
    `;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(this.config.title||`Virtual Machines`,`${t} running of ${e.length} VMs`,ni,n)}

        <div class="item-list">
          ${e.length>0?e.map(e=>R`
                  <div class="list-row">
                    <div class="row-left">
                      <span class="status-dot ${e.isRunning?`online`:`offline`}"></span>
                      ${dc(this,e.picture,`row`)}
                      <div class="vm-labels">
                        <span class="entity-name" title=${e.name}>${e.name}</span>
                        <span style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext); text-transform: capitalize;">
                          ${e.status}
                        </span>
                      </div>
                    </div>
                    <div class="row-right">
                      ${e.rebootEntityId?R`
                            <button
                              class="btn btn-compact"
                              title="Reboot VM"
                              @click=${()=>this.pressButton(e.rebootEntityId)}
                            >
                              ${q(ai,13)}
                              <span>Reboot</span>
                            </button>
                          `:B}
                      <button
                        class="btn btn-compact ${e.isRunning?``:`btn-primary`}"
                        @click=${()=>this.handleToggle(e.switchEntityId,e.isRunning,e.name)}
                      >
                        ${q(ii,13)}
                        <span>${e.isRunning?`Stop`:`Start`}</span>
                      </button>
                    </div>
                  </div>
                `):R`<div style="text-align: center; color: var(--unraid-subtext); font-size: var(--ha-font-size-s, 12px); padding: var(--ha-space-3, 12px);">No virtual machines configured</div>`}
        </div>
      </div>
      </ha-card>
    `}},editor:ts,name:`Unraid Virtual Machines Card`,description:`Monitor and manage Unraid virtual machines.`}),Q({tag:`unraid-management-agent-zfs-card`,editorTag:en,card:class extends X{static editorTag=en;getArcData(){let e=this.getEntity(`zfs_arc_hit_ratio`),t=this.getEntity(`zfs_arc_configured_max`),n=e?.state!=null&&!isNaN(Number(e.state))?Math.round(Number(e.state)):void 0,r;if(t?.state!=null){let e=t.state;if(e===`0`||e===`Auto`)r=`Auto`;else{let n=Number(e);r=!isNaN(n)&&n>0?`${J(n/1024**3,this.hass?.locale,{minimumFractionDigits:1,maximumFractionDigits:1})} GB`:`${e} ${t.attributes?.unit_of_measurement||``}`.trim()}}return{hitRatio:n,hitRatioEntityId:e?.entity_id,configuredMax:r,configuredMaxEntityId:t?.entity_id,attributes:e?.attributes}}getPoolDeviceEntities(e){let t=this.getActiveDevice();if(!this.hass?.entities||!t)return[];let n=[];for(let r of Object.values(this.hass.entities))if(r.translation_key===e&&r.device_id&&r.device_id!==t.id&&this.isServerOrChildDevice(r.device_id,t.id)){let e=this.agentStates[r.entity_id];e&&n.push(e)}return n}getPools(){let e=this.getPoolDeviceEntities(`zfs_pool_device_usage`),t=[...this.getEntities(`zfs_pool_usage`),...e],n=[...this.getEntities(`zfs_pool_health`),...this.getPoolDeviceEntities(`zfs_pool_device_health`)],r=this.getEntities(`corrupted_files`),i=new Map;for(let t of e){let e=this.hass?.entities?.[t.entity_id]?.device_id,n=t.attributes?.pool_name;e&&n&&i.set(e,n)}let a=this.getPoolDeviceEntities(`zfs_pool_device_corrupted_files`),o=new Map,s=this.getActiveDevice()?.id;if(this.hass?.states)for(let[e,t]of Object.entries(this.agentStates)){if(s&&this.hass.entities){let t=this.hass.entities[e];if(t&&t.device_id&&t.device_id!==s)continue}let n=e.match(/_zfs_([a-zA-Z0-9_-]+)_usage$/i);if(n&&n[1]){let r=t.attributes?.pool_name||n[1];if(!o.has(r)){let n=parseFloat(t.state);o.set(r,{name:t.attributes?.pool_name||r,usagePct:isNaN(n)?0:Math.round(n),totalSize:t.attributes?.total_size,usedSize:t.attributes?.used_size,freeSize:t.attributes?.free_space||t.attributes?.free_size,health:`ONLINE`,usageEntityId:e})}}}for(let e of t){let t=e.attributes?.pool_name||e.entity_id.replace(/^.*?_zfs_/,``).replace(/_usage$/,``),n=parseFloat(e.state);o.has(t)||o.set(t,{name:t,usagePct:isNaN(n)?0:Math.round(n),totalSize:e.attributes?.total_size,usedSize:e.attributes?.used_size,freeSize:e.attributes?.free_space||e.attributes?.free_size,health:`ONLINE`,usageEntityId:e.entity_id})}for(let e of n){let t=e.attributes?.pool_name||e.entity_id.replace(/^.*?_zfs_/,``).replace(/_health$/,``),n=o.get(t);n&&(n.health=e.state||`ONLINE`,n.healthEntityId=e.entity_id,e.attributes?.errors!==void 0&&(n.errors=Number(e.attributes.errors)))}for(let e of[...r,...a]){let t=this.hass?.entities?.[e.entity_id]?.device_id,n=e.attributes?.pool_name||t&&i.get(t)||e.entity_id.replace(/^.*?_zfs_/,``).replace(/_corrupted_files$/,``),r=o.get(n);if(r){let t=parseInt(e.state,10);isNaN(t)||(r.corruptedFiles=t)}}return Array.from(o.values()).sort((e,t)=>e.name.localeCompare(t.name))}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getArcData(),r=this.getPools(),i=n.hitRatio!==void 0||r.length>0;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`ZFS Storage & Cache`,nr,R`
            <span class="badge ${r.some(e=>e.health!==`ONLINE`)?`badge-warning`:`badge-online`}">
              <span class="pulse-dot"></span>
              <span>${r.length} Pool${r.length===1?``:`s`}</span>
            </span>
          `)}

        ${i?R`
              ${n.hitRatio===void 0?B:R`
                    <div class="rings-grid">
                      <button
                        type="button"
                        ?disabled=${!n.hitRatioEntityId}
                        class="interactive ring-card"
                        @click=${()=>n.hitRatioEntityId&&this.openMoreInfo(n.hitRatioEntityId)}
                        title="Click to view ARC Cache details"
                      >
                        <span data-block
                          class="ring-gauge"
                          style="--pct: ${n.hitRatio}; --ring-color: ${n.hitRatio>90?`var(--unraid-online)`:n.hitRatio>70?`var(--unraid-warning)`:`var(--unraid-error)`}"
                        >
                          <span class="ring-content ltr-value">${n.hitRatio}%</span>
                        </span>
                        <span class="ring-label">ARC Hit Ratio</span>
                        <span class="ring-subtext">
                          ${n.configuredMax?`Max: ${n.configuredMax}`:`ZFS Adaptive Cache`}
                        </span>
                      </button>
                    </div>
                  `}

              ${r.length>0?R`
                    <div class="divider"></div>
                    <div class="disk-list">
                      ${r.map(e=>{let t=e.health.toUpperCase()!==`ONLINE`,n=(e.corruptedFiles||0)>0;return R`
                          <button
                            type="button"
                            ?disabled=${!e.usageEntityId}
                            class="interactive disk-row"
                            @click=${()=>e.usageEntityId&&this.openMoreInfo(e.usageEntityId)}
                          >
                            <span data-block class="disk-main">
                              <span class="disk-icon ${t?`disk-warning`:`disk-online`}">
                                ${q(t?K:nr,18)}
                              </span>
                              <span data-block class="disk-info">
                                <span class="disk-name">${e.name}</span>
                                <span class="disk-subtext">
                                  ${e.usedSize&&e.totalSize?`${e.usedSize} / ${e.totalSize}`:`${e.usagePct}% used`}
                                  ${n?` • ${e.corruptedFiles} corrupted`:``}
                                </span>
                              </span>
                            </span>
                            <span data-block class="disk-meta">
                              <span class="disk-temp">${e.usagePct}%</span>
                              <span class="badge ${t?`badge-error`:`badge-online`}">
                                ${e.health}
                              </span>
                            </span>
                          </button>
                        `})}
                    </div>
                  `:B}
            `:R`
              <div class="empty-state">
                ${q(nr,32)}
                <div class="empty-title">No ZFS Telemetry Available</div>
                <div class="empty-subtext">Enable the ZFS collector in Unraid Management Agent to monitor pools and ARC cache.</div>
              </div>
            `}
      </div>
      </ha-card>
    `}},editor:ns,name:`Unraid ZFS Card`,description:`Monitor ZFS pools, pool health, corrupted files, and ARC cache performance`}),Q({tag:`unraid-management-agent-fans-card`,editorTag:tn,card:class extends X{static editorTag=tn;getFans(){let e=[];if(!this.hass?.states)return e;let t=this.getActiveDevice()?.id,n=new Map;for(let[e,r]of Object.entries(this.agentStates))if(e.startsWith(`number.`)&&(e.includes(`_fan_`)||e.includes(`fan_control`))){if(t&&this.hass.entities){let n=this.hass.entities[e];if(n&&n.device_id&&!this.isServerOrChildDevice(n.device_id,t))continue}let i=this.hass.entities?.[e];if(i&&i.platform!==`unraid_management_agent`&&i.platform!==`unraid`)continue;let a=r.attributes?.fan_id;a!==void 0&&n.set(String(a),e)}for(let[r,i]of Object.entries(this.agentStates)){if(!r.startsWith(`sensor.`))continue;if(t&&this.hass.entities){let e=this.hass.entities[r];if(e&&e.device_id&&!this.isServerOrChildDevice(e.device_id,t))continue}let a=this.hass.entities?.[r];if(a&&a.platform!==`unraid_management_agent`&&a.platform!==`unraid`||!(i.attributes?.unit_of_measurement===`RPM`||i.attributes?.unit_of_measurement===`rpm`||r.includes(`_fan_`)||r.endsWith(`_fan`)))continue;let o=parseInt(i.state,10),s=i.attributes?.is_failed===!0||i.attributes?.status===`failed`,c=i.attributes?.fan_id,l=this.entityName(i,i.attributes?.original_name||i.attributes?.friendly_name||r.split(`.`)[1]||`Fan`).replace(/^(?:.*?\s+)?Fan\s+/i,`Fan `).replace(/\s+RPM$/i,``).replace(/\s+Speed$/i,``).trim();e.push({id:r,name:l,rpm:isNaN(o)?0:o,rpmText:isNaN(o)?`--`:`${o} RPM`,noReading:isNaN(o),isFailed:s,fanId:c,controlEntityId:c===void 0?void 0:n.get(String(c)),rpmEntityId:r})}if(e.length===0)for(let[n,r]of Object.entries(this.agentStates)){if(!n.startsWith(`number.`))continue;if(t&&this.hass.entities){let e=this.hass.entities[n];if(e&&e.device_id&&!this.isServerOrChildDevice(e.device_id,t))continue}let i=this.hass.entities?.[n];if(i&&i.platform!==`unraid_management_agent`&&i.platform!==`unraid`||!n.includes(`_fan_`))continue;let a=r.attributes?.fan_id,o=r.attributes?.rpm==null?NaN:Number(r.attributes.rpm),s=parseFloat(r.state),c=isNaN(o)?0:o,l=isNaN(o)?isNaN(s)?r.state:`${Math.round(s)}%`:`${o} RPM`,u=this.entityName(r,r.attributes?.original_name||r.attributes?.friendly_name||n.split(`.`)[1]||`Fan`).replace(/^(?:.*?\s+)?Fan\s+/i,`Fan `).replace(/\s+RPM$/i,``).replace(/\s+Speed$/i,``).trim();e.push({id:n,name:u,rpm:c,rpmText:l,isFailed:!1,fanId:a,controlEntityId:n,rpmEntityId:n})}return e.sort((e,t)=>e.name.localeCompare(t.name,void 0,{numeric:!0}))}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getFans(),r=n.length===0?this.getServerRegistryEntries()?.filter(e=>e.entity_id.startsWith(`sensor.`)&&(e.translation_key===`fan`||e.translation_key===`hwmon_device_fan`||e.config_entry_id&&e.unique_id.startsWith(`${e.config_entry_id}_fan_`)))??[]:[],i=r.filter(e=>e.disabled_by).length,a=r.filter(e=>!e.disabled_by&&!this.hass?.states[e.entity_id]),o=i>0?`Fan sensors are disabled`:a.length>0?`Fan sensors are registered but have no state`:`No Fan Sensors Found`,s=i>0?`${i} fan sensor${i===1?` is`:`s are`} disabled. Enable them in Settings → Entities.`:a.length>0?`Check the integration options and diagnostics for fan sensor data.`:`Check the selected server, its fan entities in Settings → Entities, and the integration diagnostics for reported fans.`;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`Cooling & Fans`,sr,n.length>0?R`
            <span class="badge ${n.some(e=>e.isFailed)?`badge-error`:`badge-online`}">
              <span class="pulse-dot"></span>
              <span>${n.length} Fan${n.length===1?``:`s`}</span>
            </span>
          `:void 0)}

        ${n.length===0?R`
              <div class="empty-state">
                ${q(sr,32)}
                <div class="empty-title">${o}</div>
                <div class="empty-subtext">${s}</div>
              </div>
            `:R`
              <div class="disk-list">
                ${n.map(e=>R`
                    <button
                      type="button"
                      class="interactive disk-row"
                      @click=${()=>this.openMoreInfo(e.controlEntityId||e.rpmEntityId)}
                      title="Click to view fan details / controls"
                    >
                      <span data-block class="disk-main">
                        <span class="disk-icon ${e.isFailed?`disk-warning`:`disk-online`}">
                          ${q(e.isFailed?K:sr,18)}
                        </span>
                        <span data-block class="disk-info">
                          <span class="disk-name">${e.name}</span>
                          <span class="disk-subtext">
                            ${e.isFailed?`Fan Fault Detected`:e.noReading?`No reading`:e.rpm>0?`Operating Normally`:`Stopped / Idle`}
                          </span>
                        </span>
                      </span>
                      <span data-block class="disk-meta">
                        <span class="disk-temp" style="color: ${e.isFailed?`var(--unraid-error)`:e.rpm>2e3?`var(--unraid-warning)`:`var(--unraid-text)`};">
                          ${e.rpmText}
                        </span>
                        ${e.isFailed?R`<span class="badge badge-error">FAULT</span>`:e.noReading?B:e.rpm>0?R`<span class="badge badge-online">ACTIVE</span>`:R`<span class="badge">OFF</span>`}
                      </span>
                    </button>
                  `)}
              </div>
            `}
      </div>
      </ha-card>
    `}},editor:rs,name:`Unraid Fans Card`,description:`Monitor system cooling fans, RPM speeds, and control statuses`});var rl={gpu_device_utilization:`utilization`,gpu_device_temperature:`temperature`,gpu_device_power:`power`,gpu_device_energy:`energy`,gpu_device_vram_usage:`vram_usage`};Q({tag:`unraid-management-agent-gpu-card`,editorTag:nn,card:class extends X{static editorTag=nn;getGpus(){let e=new Map;if(!this.hass?.states)return[];let t=this.getActiveDevice(),n=t?.id,r=t?.name?this.slugifyDeviceName(t.name):void 0;for(let[t,i]of Object.entries(this.agentStates)){if(!t.startsWith(`sensor.`))continue;let a=this.hass.entities?.[t],o=a?.device_id?this.hass.devices?.[a.device_id]:void 0,s=o?.parent_device_id?o:void 0;if(n&&a?.device_id){if(a.device_id!==n&&s?.parent_device_id!==n)continue}else if(r&&!t.includes(r))continue;let c=s?void 0:t.match(/_gpu_(?:(.+?)_)?(utilization|temperature|power|energy|memory_utilization|vram_usage)(?:_(\d+))?$/i),l=s?rl[a?.translation_key??``]:c?.[2]?.toLowerCase();if(!l)continue;let u=s?s.id:c?.[1]||`0`,d=s?`device:${s.id}`:`${u.toLowerCase()}${c?.[3]?`#${c[3]}`:``}`;if(!e.has(d)){let t=parseInt(u,10),n=isNaN(t)?e.size:t,r=typeof i.attributes?.friendly_name==`string`?i.attributes.friendly_name.replace(/^(?:.*?\s+)?(?:GPU\s+)?/i,``).replace(/\s+(?:Utilization|Temperature|Power|Energy|VRAM|Usage).*$/i,``):void 0,a=s?.name_by_user||s?.name?.replace(/^GPU\s*·\s*/i,``)||void 0,o=this.entityName(i,a||(typeof i.attributes?.gpu_name==`string`?i.attributes.gpu_name:void 0)||r||(u===`0`?`GPU ${n}`:u.replace(/_/g,` `).replace(/\b\w/g,e=>e.toUpperCase()))),c=i.attributes?.gpu_driver_version||i.attributes?.driver_version||void 0;e.set(d,{index:n,name:o,nameFromDevice:a!==void 0,driver:c})}let f=e.get(d);i.attributes?.gpu_name&&!f.nameFromDevice&&(!f.name||f.name.startsWith(`GPU `))&&(f.name=i.attributes.gpu_name),(i.attributes?.gpu_driver_version||i.attributes?.driver_version)&&!f.driver&&(f.driver=i.attributes.gpu_driver_version||i.attributes.driver_version);let p=parseFloat(i.state);l===`utilization`?(f.utilizationPct=isNaN(p)?void 0:Math.round(p),f.utilizationEntityId=t):l===`temperature`?(f.temp=isNaN(p)?void 0:Math.round(p),f.tempEntityId=t):l===`power`?(f.power=isNaN(p)?void 0:Math.round(p),f.powerEntityId=t):l===`energy`?(f.energy=isNaN(p)?void 0:p,f.energyEntityId=t):(l===`memory_utilization`||l===`vram_usage`)&&(f.memUtilPct=isNaN(p)?void 0:Math.round(p),f.memUtilEntityId=t)}return Array.from(e.values()).sort((e,t)=>e.index-t.index)}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getGpus();return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`GPU Accelerators`,or,R`
            <span class="badge ${n.length>0?`badge-online`:``}">
              <span class="pulse-dot"></span>
              <span>${n.length} GPU${n.length===1?``:`s`}</span>
            </span>
          `)}

        ${n.length===0?R`
              <div class="empty-state">
                ${q(or,32)}
                <div class="empty-title">No GPU Telemetry Available</div>
                <div class="empty-subtext">Enable GPU monitoring or install NVIDIA / Intel GPU plugins to view GPU stats.</div>
              </div>
            `:R`
              <div class="gpu-grid" style="display: flex; flex-direction: column; gap: var(--ha-space-3, 12px);">
                ${n.map(e=>{let t=e.utilizationPct??0;return R`
                    <div class="ring-card" style="padding: var(--ha-space-3, 12px); background: color-mix(in srgb, var(--unraid-text) 3%, transparent); border-radius: var(--ha-border-radius-md, 8px);">
                      <div class="gpu-header">
                        <div class="gpu-name">
                          ${q(or,20)}
                          <span class="entity-name" title=${e.name}>${e.name}</span>
                        </div>
                        ${e.driver?R`<span class="badge gpu-driver ltr-value">${e.driver}</span>`:B}
                      </div>

                      <div class="rings-grid" style="grid-template-columns: repeat(auto-fit, minmax(90px, 1fr));">
                        ${e.utilizationPct===void 0?B:R`
                              <button
                                type="button"
                                ?disabled=${!e.utilizationEntityId}
                                class="interactive ring-card"
                                @click=${()=>e.utilizationEntityId&&this.openMoreInfo(e.utilizationEntityId)}
                                title="Click for GPU load details"
                              >
                                <span data-block
                                  class="ring-gauge"
                                  style="--pct: ${t}; --ring-color: ${t>80?`var(--unraid-error)`:t>50?`var(--unraid-warning)`:`var(--unraid-online)`}"
                                >
                                  <span class="ring-content ltr-value">${t}%</span>
                                </span>
                                <span class="ring-label">GPU Load</span>
                              </button>
                            `}

                        ${e.temp===void 0?B:R`
                              <button
                                type="button"
                                ?disabled=${!e.tempEntityId}
                                class="interactive ring-card"
                                @click=${()=>e.tempEntityId&&this.openMoreInfo(e.tempEntityId)}
                                title="Click for Temperature details"
                              >
                                <span data-block
                                  class="ring-gauge"
                                  style="--pct: ${Math.min(100,Math.round(e.temp/90*100))}; --ring-color: ${e.temp>80?`var(--unraid-error)`:e.temp>65?`var(--unraid-warning)`:`var(--unraid-info)`}"
                                >
                                  <span class="ring-content ltr-value">${e.temp}°C</span>
                                </span>
                                <span class="ring-label">Temperature</span>
                              </button>
                            `}

                        ${e.power===void 0?B:R`
                              <button
                                type="button"
                                ?disabled=${!e.powerEntityId}
                                class="interactive ring-card"
                                @click=${()=>e.powerEntityId&&this.openMoreInfo(e.powerEntityId)}
                                title="Click for Power details"
                              >
                                <span data-block class="ring-gauge" style="--pct: 60; --ring-color: var(--unraid-accent)">
                                  <span class="ring-content ltr-value">${e.power}W</span>
                                </span>
                                <span class="ring-label">Power Draw</span>
                                ${e.energy===void 0?B:R`<span class="ring-subtext">${J(e.energy,this.hass?.locale,{maximumFractionDigits:2})} kWh</span>`}
                              </button>
                            `}

                        ${e.memUtilPct===void 0?B:R`
                              <button
                                type="button"
                                ?disabled=${!e.memUtilEntityId}
                                class="interactive ring-card"
                                @click=${()=>e.memUtilEntityId&&this.openMoreInfo(e.memUtilEntityId)}
                                title="Click for VRAM details"
                              >
                                <span data-block class="ring-gauge" style="--pct: ${e.memUtilPct}; --ring-color: var(--unraid-info)">
                                  <span class="ring-content ltr-value">${e.memUtilPct}%</span>
                                </span>
                                <span class="ring-label">VRAM Usage</span>
                              </button>
                            `}
                      </div>
                    </div>
                  `})}
              </div>
            `}
      </div>
      </ha-card>
    `}},editor:is,name:`Unraid GPU Card`,description:`Monitor graphics cards utilization, temperature, power draw, and VRAM`}),Q({tag:`unraid-management-agent-notifications-card`,editorTag:rn,card:class extends X{static editorTag=rn;static styles=[...X.styles,o`
      .notif-actions {
        display: flex;
        flex-wrap: wrap;
        gap: var(--ha-space-2, 8px);
      }
      .notif-error {
        margin: var(--ha-space-2, 8px) 0 0;
        color: var(--unraid-error);
        font-size: var(--ha-font-size-s, 12px);
      }
    `];static properties={...X.properties,_confirmPurge:{state:!0},_busy:{state:!0},_error:{state:!0}};constructor(){super(),this._confirmPurge=!1,this._busy=!1,this._error=``}updated(){let e=this.renderRoot.querySelector(`dialog`);this._confirmPurge&&e&&!e.open?typeof e.showModal==`function`?e.showModal():e.setAttribute(`open`,``):!this._confirmPurge&&e?.open&&(typeof e.close==`function`?e.close():e.removeAttribute(`open`))}getServerConfigEntryId(){return this.getActiveDevice()?.identifiers?.find(([e])=>e===`unraid_management_agent`)?.[1]}async runArchiveNotifications(e){if(!this.hass||this._busy||!this.getEntity(`archive_all_notifications`,`button`))return;let t=this.getServerConfigEntryId(),n={};t&&(n.config_entry_id=t),e&&(n.importance=e),this._busy=!0,this._error=``;try{await this.hass.callService(`unraid_management_agent`,`archive_notifications`,n)}catch{this._error=`The notification action failed. Check server permissions and connection.`}finally{this._busy=!1}}async runPurgeArchived(){if(!this.hass||this._busy)return;if(!this.getEntity(`archive_all_notifications`,`button`)){this._confirmPurge=!1;return}let e=this.getServerConfigEntryId(),t=e?{config_entry_id:e}:{};this._busy=!0,this._error=``;try{await this.hass.callService(`unraid_management_agent`,`purge_archived_notifications`,t),this._confirmPurge=!1}catch{this._error=`Purging archived notifications failed. Check server permissions and connection.`}finally{this._busy=!1}}renderPurgeConfirmation(){let e=`Purge archived notifications?`,t=R`
      <p>All archived notifications on this Unraid server will be permanently deleted. Unread notifications will be kept.</p>
      ${this._error?R`<p role="alert" class="notif-error">${this._error}</p>`:B}
    `,n=R`
      <div class="dialog-actions" slot="footer">
        <button
          type="button"
          class="btn"
          autofocus
          ?disabled=${this._busy}
          @click=${()=>{this._confirmPurge=!1}}
        >Cancel</button>
        <button
          type="button"
          class="btn btn-danger"
          ?disabled=${this._busy}
          @click=${()=>void this.runPurgeArchived()}
        >${this._busy?`Working…`:`Purge`}</button>
      </div>
    `;return customElements.get(`ha-dialog`)?R`<ha-dialog
        type="alert"
        width="small"
        .open=${this._confirmPurge}
        .headerTitle=${e}
        .preventScrimClose=${this._busy}
        @closed=${()=>{this._confirmPurge=!1}}
      >${t}${n}</ha-dialog>`:R`<dialog
      aria-labelledby="notif-purge-title"
      @cancel=${e=>{this._busy?e.preventDefault():this._confirmPurge=!1}}
      @close=${()=>{this._confirmPurge=!1}}
    >
      <h2 id="notif-purge-title">${e}</h2>${t}${n}
    </dialog>`}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getEntity(`notifications_unread_alert`),r=this.getEntity(`notifications_unread_warning`),i=this.getEntity(`notifications_unread_info`),a=this.getEntity(`notification_count`)||this.getEntity(`notifications`),o=this.getEntity(`notification_event`,`event`)||this.getEntity(`notification`,`event`),s=this.getEntity(`archive_all_notifications`,`button`),c=Number(n?.state)||0,l=Number(r?.state)||0,u=Number(i?.state)||0,d=Number(a?.state)||c+l+u,f=a?.attributes?.archived_count,p=typeof f==`number`&&Number.isFinite(f)?f:void 0,m=d>0,h=!!s,g=u>0&&u<d,_=l>0&&l<d,v=p===void 0||p>0,y=!!o?.state&&o?.state!==`unavailable`&&o?.state!==`unknown`,b=!!(o?.attributes?.subject||o?.attributes?.description||o?.attributes?.message),x=y&&b?o?.attributes:void 0;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`Notifications Center`,dn,R`
            <span class="badge ${c>0?`badge-error`:l>0?`badge-warning`:`badge-online`}">
              <span class="pulse-dot"></span>
              <span>${d} Unread</span>
            </span>
          `)}

        <div class="rings-grid">
          <button
            type="button"
            ?disabled=${!n}
            class="interactive ring-card"
            @click=${()=>n&&this.openMoreInfo(n.entity_id)}
            title="Click for Alerts"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${c>0?100:0}; --ring-color: var(--unraid-error)"
            >
              <span class="ring-content">${c}</span>
            </span>
            <span class="ring-label">Alerts</span>
            <span class="ring-subtext">Critical Issues</span>
          </button>

          <button
            type="button"
            ?disabled=${!r}
            class="interactive ring-card"
            @click=${()=>r&&this.openMoreInfo(r.entity_id)}
            title="Click for Warnings"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${l>0?100:0}; --ring-color: var(--unraid-warning)"
            >
              <span class="ring-content">${l}</span>
            </span>
            <span class="ring-label">Warnings</span>
            <span class="ring-subtext">Action Required</span>
          </button>

          <button
            type="button"
            ?disabled=${!i}
            class="interactive ring-card"
            @click=${()=>i&&this.openMoreInfo(i.entity_id)}
            title="Click for Informational"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${u>0?100:0}; --ring-color: var(--unraid-info)"
            >
              <span class="ring-content">${u}</span>
            </span>
            <span class="ring-label">Notices</span>
            <span class="ring-subtext">System Information</span>
          </button>
        </div>

        ${h?R`
              <div class="divider"></div>
              <div class="notif-actions">
                <button
                  type="button"
                  class="btn"
                  ?disabled=${!m||this._busy}
                  @click=${()=>void this.runArchiveNotifications()}
                >Archive All</button>
                ${g?R`
                      <button
                        type="button"
                        class="btn"
                        ?disabled=${this._busy}
                        @click=${()=>void this.runArchiveNotifications(`info`)}
                      >Archive Notices</button>
                    `:B}
                ${_?R`
                      <button
                        type="button"
                        class="btn"
                        ?disabled=${this._busy}
                        @click=${()=>void this.runArchiveNotifications(`warning`)}
                      >Archive Warnings</button>
                    `:B}
                <button
                  type="button"
                  class="btn btn-danger"
                  ?disabled=${!v||this._busy}
                  @click=${()=>{this._error=``,this._confirmPurge=!0}}
                >${p===void 0?`Purge Archive`:`Purge Archive (${p})`}</button>
              </div>
              ${this._error&&!this._confirmPurge?R`<p role="alert" class="notif-error">${this._error}</p>`:B}
            `:B}

        ${!m&&!x?R`
              <div class="divider"></div>
              <div class="empty-state">
                ${q(er,32)}
                <div class="empty-title">All Clear</div>
                <div class="empty-subtext">There are no unread notifications on this Unraid server.</div>
              </div>
            `:x?R`
              <div class="divider"></div>
              <div class="disk-list">
                <div class="disk-row">
                  <div class="disk-main">
                    <span class="disk-icon ${x.importance===`alert`?`disk-warning`:`disk-online`}">
                      ${q(x.importance===`alert`||x.importance===`warning`?K:ei,18)}
                    </span>
                    <div class="disk-info">
                      <span class="disk-name">${x.subject||`Latest Notification`}</span>
                      <span class="disk-subtext">${x.description||x.message||`No message content`}</span>
                    </div>
                  </div>
                  <div class="disk-meta">
                    <span class="badge ${x.importance===`alert`?`badge-error`:x.importance===`warning`?`badge-warning`:`badge-online`}">
                      ${x.importance||`Info`}
                    </span>
                  </div>
                </div>
              </div>
            `:B}
      </div>
      ${h?this.renderPurgeConfirmation():B}
      </ha-card>
    `}},editor:as,name:`Unraid Notifications Card`,description:`View Unraid notification counts, severity alerts, and latest messages`});var il=1;Q({tag:`unraid-management-agent-maintenance-card`,editorTag:an,card:class extends X{static editorTag=an;getPluginUpdateEntities(){return Object.values(this.agentStates).filter(e=>{if(!e.entity_id.startsWith(`update.`))return!1;let t=this.hass?.entities?.[e.entity_id];if(t?.translation_key)return t.translation_key===`plugin`;let n=e.entity_id.split(`.`)[1]||``;return n.includes(`_plugin_`)&&!n.endsWith(`_os_update`)})}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getEntity(`last_parity_check`),r=this.getEntity(`next_parity_check`),i=this.getEntity(`parity_check_running`,`binary_sensor`),a=this.getEntity(`parity_valid`,`binary_sensor`),o=this.getEntity(`flash_usage`),s=this.getEntity(`flash_free_space`),c=this.getEntity(`plugins_with_updates`)||this.getEntity(`plugin_updates`),l=this.getEntity(`container_updates_available`),u=this.getPluginUpdateEntities(),d=u.filter(e=>!!e.attributes?.in_progress),f=u.filter(e=>e.state===`on`),p=f.filter(e=>(Number(e.attributes?.supported_features)&il)!==0),m=u.filter(e=>!!e.attributes?.in_progress||e.state===`on`),h=i?.state===`on`,g=a?.state===`on`,_=ro(s,this.hass?.locale),v=Math.round(Number(o?.state)||0),y=Math.max(Number(c?.state)||0,f.length),b=Number(l?.state)||0,x=y+b,S=n?.attributes?.duration||n?.attributes?.last_duration,C=n?.attributes?.result||n?.state,w=n?.attributes?.errors,T=d.length>0||x>0?`badge-warning`:`badge-online`,E=d.length>0?`Updating Plugins`:x>0?`${x} Updates`:`Up to Date`,D=`All plugins are up to date`;if(d.length>0){let e=d[0];D=`Updating ${d.length===1&&e?String(e.attributes?.title||e.entity_id):`${d.length} plugins`} in progress`}else y>0&&(D=`${y} plugin updates pending${f.length>0?p.length>0?` • ${p.length} installable`:` • Display only`:``}`);let O=d.length>0||y>0?`badge-warning`:`badge-online`,k=d.length>0?`UPDATING`:y>0?`${y} NEW`:`CURRENT`;return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`Maintenance & Operations`,ra,R`
            <span class="badge ${T}">
              <span class="pulse-dot"></span>
              <span>${E}</span>
            </span>
          `)}

        <div class="rings-grid">
          <button
            type="button"
            ?disabled=${!o}
            class="interactive ring-card"
            @click=${()=>o&&this.openMoreInfo(o.entity_id)}
            title="Click for Flash USB details"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${v}; --ring-color: ${v>80?`var(--unraid-error)`:v>60?`var(--unraid-warning)`:`var(--unraid-online)`}"
            >
              <span class="ring-content">${v}%</span>
            </span>
            <span class="ring-label">Flash Boot Drive</span>
            <span class="ring-subtext">${_?`${_} Free`:`USB Boot Drive`}</span>
          </button>

          <button
            type="button"
            ?disabled=${!n}
            class="interactive ring-card"
            @click=${()=>n&&this.openMoreInfo(n.entity_id)}
            title="Click for Parity status"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${h?50:100}; --ring-color: ${g?`var(--unraid-error)`:`var(--unraid-online)`}"
            >
              <span class="ring-content">${h?`SYNC`:g?`FAIL`:`OK`}</span>
            </span>
            <span class="ring-label">Parity Health</span>
            <span class="ring-subtext">${w===void 0?`Parity Protected`:`${w} Sync Errors`}</span>
          </button>
        </div>

        <div class="divider"></div>

        <div class="disk-list">
          <button
            type="button"
            ?disabled=${!n}
            class="interactive disk-row"
            @click=${()=>n&&this.openMoreInfo(n.entity_id)}
          >
            <span data-block class="disk-main">
              <span class="disk-icon ${w?`disk-warning`:`disk-online`}">
                ${q(li,18)}
              </span>
              <span data-block class="disk-info">
                <span class="disk-name">Last Parity Check</span>
                <span class="disk-subtext">
                  ${C&&C!==n?.state?C:`Completed`}
                  ${S?` • Duration: ${S}`:``}
                  ${w===void 0?``:w===0?` • 0 sync errors`:` • ${w} errors`}
                </span>
              </span>
            </span>
            <span data-block class="disk-meta">
              <span class="disk-temp">${io(n?.state,this.hass?.locale,this.hass?.config?.time_zone)}</span>
            </span>
          </button>

          ${r?.state&&r.state!==`unavailable`&&r.state!==`unknown`?R`
                <button
                  type="button"
                  class="interactive disk-row"
                  @click=${()=>this.openMoreInfo(r.entity_id)}
                >
                  <span data-block class="disk-main">
                    <span class="disk-icon disk-online">
                      ${q(tr,18)}
                    </span>
                    <span data-block class="disk-info">
                      <span class="disk-name">Next Scheduled Parity</span>
                      <span class="disk-subtext">
                        Automated Parity Verification${r.attributes?.mode?` (${typeof r.attributes.mode==`string`?r.attributes.mode.charAt(0).toUpperCase()+r.attributes.mode.slice(1):r.attributes.mode})`:``}
                      </span>
                    </span>
                  </span>
                  <span data-block class="disk-meta">
                    <span class="disk-temp">${io(r.state,this.hass?.locale,this.hass?.config?.time_zone)}</span>
                  </span>
                </button>
              `:B}

          ${c||m.length>0?R`
                <button
                  type="button"
                  ?disabled=${!c&&m.length===0}
                  class="interactive disk-row"
                  @click=${()=>{let e=c?.entity_id||m[0]?.entity_id;e&&this.openMoreInfo(e)}}
                >
                  <span data-block class="disk-main">
                    <span class="disk-icon ${d.length>0||y>0?`disk-warning`:`disk-online`}">
                      ${q(ir,18)}
                    </span>
                    <span data-block class="disk-info">
                      <span class="disk-name">Plugin Updates</span>
                      <span class="disk-subtext">${D}</span>
                    </span>
                  </span>
                  <span data-block class="disk-meta">
                    <span class="badge ${O}">
                      ${k}
                    </span>
                  </span>
                </button>
              `:B}

          ${m.map(e=>{let t=String(e.attributes?.title||this.entityName(e,e.entity_id)),n=e.attributes?.installed_version,r=e.attributes?.latest_version,i=!!e.attributes?.in_progress,a=(Number(e.attributes?.supported_features)&il)!==0,o=!!e.attributes?.protected,s=n&&r&&n!==r?`${n} → ${r}`:r?String(r):`Update available`,c=i?`UPDATING`:a?`INSTALLABLE`:o?`PROTECTED`:`MANUAL`,l=i?`badge-warning`:a?`badge-online`:`badge-standby`;return R`
              <button
                type="button"
                class="interactive disk-row"
                @click=${()=>this.openMoreInfo(e.entity_id)}
              >
                <span data-block class="disk-main">
                  <span class="disk-icon ${i?`disk-warning`:`disk-online`}">
                    ${q(ir,18)}
                  </span>
                  <span data-block class="disk-info">
                    <span class="disk-name">${t}</span>
                    <span class="disk-subtext">${s}</span>
                  </span>
                </span>
                <span data-block class="disk-meta">
                  <span class="badge ${l}">${c}</span>
                </span>
              </button>
            `})}

          ${l?R`
                <button
                  type="button"
                  class="interactive disk-row"
                  @click=${()=>this.openMoreInfo(l.entity_id)}
                >
                  <span data-block class="disk-main">
                    <span class="disk-icon ${b>0?`disk-warning`:`disk-online`}">
                      ${q(ir,18)}
                    </span>
                    <span data-block class="disk-info">
                      <span class="disk-name">Docker Image Updates</span>
                      <span class="disk-subtext">${b>0?`${b} container image updates available`:`All container images are current`}</span>
                    </span>
                  </span>
                  <span data-block class="disk-meta">
                    <span class="badge ${b>0?`badge-warning`:`badge-online`}">
                      ${b>0?`${b} NEW`:`CURRENT`}
                    </span>
                  </span>
                </button>
              `:B}
        </div>
      </div>
      </ha-card>
    `}},editor:os,name:`Unraid Maintenance Card`,description:`Parity verification history, flash drive health, and plugin/container update status`}),Q({tag:`unraid-management-agent-remote-shares-card`,editorTag:on,card:class extends X{static editorTag=on;getRemoteShares(){let e=new Map;if(!this.hass?.states)return[];let t=this.getActiveDevice()?.id;for(let[n,r]of Object.entries(this.agentStates)){if(t&&this.hass.entities){let e=this.hass.entities[n];if(e&&e.device_id&&e.device_id!==t)continue}let i=n.match(/_remote_share_([a-zA-Z0-9_-]+)_(usage|mounted|mount)$/i);if(!i||!i[1]||!i[2])continue;let a=i[1].toLowerCase(),o=this.entityName(r,r.attributes?.friendly_name||i[1]||`Remote Share`).replace(/^(?:.*?\s+)?Remote Share\s+/i,``).replace(/\s+(?:usage|mounted|mount)$/i,``).trim();e.has(a)||e.set(a,{name:o,isMounted:!0});let s=e.get(a),c=i[2].toLowerCase();if(c===`usage`){s.usageEntityId=n;let e=parseFloat(r.state);s.usagePct=isNaN(e)?void 0:Math.round(e),s.used=r.attributes?.used,s.total=r.attributes?.total,s.free=r.attributes?.free}else c===`mounted`?(s.mountedEntityId=n,s.isMounted=r.state===`on`||r.state===`true`):c===`mount`&&(s.mountSwitchEntityId=n,s.mountedEntityId||(s.isMounted=r.state===`on`))}return Array.from(e.values()).sort((e,t)=>e.name.localeCompare(t.name))}handleToggleMount(e){e.mountSwitchEntityId&&(!e.isMounted||confirm(`Are you sure you want to unmount remote share "${e.name}"?`))&&this.toggleEntity(e.mountSwitchEntityId)}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getRemoteShares();return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`Remote SMB & NFS Shares`,si,R`
            <span class="badge ${n.some(e=>e.isMounted)?`badge-online`:``}">
              <span class="pulse-dot"></span>
              <span>${n.length} Discovered</span>
            </span>
          `)}

        ${n.length===0?R`
              <div class="empty-state">
                ${q(si,32)}
                <div class="empty-title">No Remote Shares Found</div>
                <div class="empty-subtext">Mount remote SMB or NFS shares using the Unassigned Devices plugin on Unraid.</div>
              </div>
            `:R`
              <div class="disk-list">
                ${n.map(e=>R`
                    <div class="disk-row">
                      <button
                        type="button"
                        ?disabled=${!e.usageEntityId}
                        class="interactive disk-main"
                        @click=${()=>e.usageEntityId&&this.openMoreInfo(e.usageEntityId)}
                      >
                        <span class="disk-icon ${e.isMounted?`disk-online`:`disk-standby`}">
                          ${q(lr,18)}
                        </span>
                        <span data-block class="disk-info">
                          <span class="disk-name">${e.name}</span>
                          <span class="disk-subtext">
                            ${e.isMounted?e.used&&e.total?`${e.used} / ${e.total}`:e.usagePct===void 0?`Mounted`:`${e.usagePct}% used`:`Unmounted`}
                          </span>
                        </span>
                      </button>

                      <div class="disk-meta" style="align-items: center; gap: var(--ha-space-2, 8px);">
                        ${e.usagePct===void 0?B:R`<span class="disk-temp">${e.usagePct}%</span>`}
                        ${e.mountSwitchEntityId?R`
                              <button
                                class="btn-icon ${e.isMounted?`active`:``}"
                                @click=${()=>this.handleToggleMount(e)}
                                title="${e.isMounted?`Unmount Remote Share`:`Mount Remote Share`}"
                                style="border: none; background: transparent; cursor: pointer; color: ${e.isMounted?`var(--unraid-online)`:`var(--unraid-subtext)`}; padding: var(--ha-space-1, 4px);"
                              >
                                ${q(ii,18)}
                              </button>
                            `:R`
                              <span class="badge ${e.isMounted?`badge-online`:``}">
                                ${e.isMounted?`MOUNTED`:`UNMOUNTED`}
                              </span>
                            `}
                      </div>
                    </div>
                  `)}
              </div>
            `}
      </div>
      </ha-card>
    `}},editor:ss,name:`Unraid Remote Shares Card`,description:`Monitor and mount remote network SMB/NFS storage shares`}),Q({tag:`unraid-management-agent-unassigned-devices-card`,editorTag:sn,card:class extends X{static editorTag=sn;getDevices(){let e=new Map;if(!this.hass?.states)return[];let t=this.getActiveDevice()?.id;for(let[n,r]of Object.entries(this.agentStates)){if(t&&this.hass.entities){let e=this.hass.entities[n];if(e&&e.device_id&&e.device_id!==t)continue}let i=n.match(/_unassigned_device_([a-zA-Z0-9_-]+)_(size|usage|mounted|temperature|temp)$/i);if(!i||!i[1]||!i[2])continue;let a=i[1].toLowerCase(),o=this.entityName(r,r.attributes?.friendly_name||i[1]||`Unassigned Device`).replace(/^(?:.*?\s+)?Unassigned Device\s+/i,``).replace(/\s+(?:size|usage|mounted|temperature|temp)$/i,``).trim();e.has(a)||e.set(a,{id:i[1],name:o,isMounted:!1});let s=e.get(a),c=i[2].toLowerCase();if(c===`size`)s.sizeEntityId=n,s.size=`${Y(r.state,this.hass?.locale)??r.state} ${r.attributes?.unit_of_measurement||``}`.trim(),s.fsType=r.attributes?.filesystem;else if(c===`usage`){let e=parseFloat(r.state);s.usagePct=isNaN(e)?void 0:Math.round(e)}else c===`mounted`?(s.mountedEntityId=n,s.isMounted=r.state===`on`||r.state===`true`):(c===`temperature`||c===`temp`)&&(s.temp=`${Y(r.state,this.hass?.locale)??r.state}°C`)}return Array.from(e.values()).sort((e,t)=>e.name.localeCompare(t.name))}render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`,n=this.getDevices();return R`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(t,`Unassigned Storage Devices`,dr,R`
            <span class="badge ${n.length>0?`badge-online`:``}">
              <span class="pulse-dot"></span>
              <span>${n.length} Connected</span>
            </span>
          `)}

        ${n.length===0?R`
              <div class="empty-state">
                ${q(dr,32)}
                <div class="empty-title">No Unassigned Disks Found</div>
                <div class="empty-subtext">All connected disks are assigned to the array or pools.</div>
              </div>
            `:R`
              <div class="disk-list">
                ${n.map(e=>R`
                    <button
                      type="button"
                      class="interactive disk-row"
                      @click=${()=>(e.sizeEntityId||e.mountedEntityId)&&this.openMoreInfo(e.sizeEntityId||e.mountedEntityId)}
                    >
                      <span data-block class="disk-main">
                        <span class="disk-icon ${e.isMounted?`disk-online`:`disk-standby`}">
                          ${q(ur,18)}
                        </span>
                        <span data-block class="disk-info">
                          <span class="disk-name">${e.name}</span>
                          <span class="disk-subtext">
                            ${e.size?e.size:`Disk`}
                            ${e.fsType?` • ${e.fsType}`:``}
                            ${e.temp?` • ${e.temp}`:``}
                          </span>
                        </span>
                      </span>
                      <span data-block class="disk-meta">
                        ${e.usagePct===void 0?B:R`<span class="disk-temp">${e.usagePct}%</span>`}
                        <span class="badge ${e.isMounted?`badge-online`:``}">
                          ${e.isMounted?`MOUNTED`:`UNMOUNTED`}
                        </span>
                      </span>
                    </button>
                  `)}
              </div>
            `}
      </div>
      </ha-card>
    `}},editor:cs,name:`Unraid Unassigned Devices Card`,description:`Monitor unassigned storage drives, partitions, and external USB disks`});var al=[[`overview`,oi,`Overview`],[`storage`,ur,`Storage`],[`zfs`,nr,`ZFS`],[`shares`,lr,`Shares`],[`remote-shares`,si,`Remote`],[`unassigned`,dr,`Unassigned`],[`network`,ti,`Network`],[`docker`,rr,`Docker`],[`vms`,ni,`VMs`],[`fans`,sr,`Fans`],[`gpu`,or,`GPU`],[`ups`,cr,`UPS`],[`maintenance`,ra,`Maintenance`],[`notifications`,dn,`Notifications`]];Q({tag:`unraid-management-agent-dashboard-card`,editorTag:cn,card:class extends X{static editorTag=cn;static properties={...X.properties,_activeTab:{state:!0}};constructor(){super(),this._activeTab=`overview`}_onTabKeydown=async e=>{let t=al.findIndex(([e])=>e===this._activeTab),n=getComputedStyle(this).direction===`rtl`,r={ArrowRight:t+(n?-1:1),ArrowLeft:t+(n?1:-1),Home:0,End:al.length-1}[e.key];r!==void 0&&(e.preventDefault(),this._activeTab=al[(r+al.length)%al.length][0],await this.updateComplete,this.shadowRoot?.querySelector(`#tab-${this._activeTab}`)?.focus())};render(){let e=this.getActiveDevice(),t=this.config.title||e?.name_by_user||e?.name||`Unraid Server`;return R`
      <ha-card>
        <div class="uma-card-content">
        <div class="header">
          <div class="header-main">
            <div class="header-icon">${q(oi,22)}</div>
            <div class="header-titles">
              <span class="header-title">${t} Dashboard</span>
              <span class="header-subtitle">Unraid Management Agent</span>
            </div>
          </div>
        </div>
        <div class="tab-strip" role="tablist" aria-label="Dashboard section" @keydown=${this._onTabKeydown}>
          ${al.map(([e,t,n])=>R`
              <button
                type="button"
                role="tab"
                id="tab-${e}"
                class="tab-btn ${this._activeTab===e?`active`:``}"
                aria-selected=${this._activeTab===e}
                aria-controls="dashboard-panel"
                tabindex=${this._activeTab===e?0:-1}
                @click=${t=>{this._activeTab=e,t.currentTarget.scrollIntoView?.({block:`nearest`,inline:`nearest`})}}
              >
                ${q(t,14)} ${n}
              </button>
            `)}
        </div>
        <div role="tabpanel" id="dashboard-panel" aria-labelledby="tab-${this._activeTab}">
          ${this._activeTab===`overview`?R`<unraid-management-agent-server-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-server-card`,embedded:!0}}></unraid-management-agent-server-card>`:B}
          ${this._activeTab===`storage`?R`<unraid-management-agent-storage-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-storage-card`,embedded:!0}}></unraid-management-agent-storage-card>`:B}
          ${this._activeTab===`zfs`?R`<unraid-management-agent-zfs-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-zfs-card`,embedded:!0}}></unraid-management-agent-zfs-card>`:B}
          ${this._activeTab===`shares`?R`<unraid-management-agent-shares-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-shares-card`,embedded:!0}}></unraid-management-agent-shares-card>`:B}
          ${this._activeTab===`remote-shares`?R`<unraid-management-agent-remote-shares-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-remote-shares-card`,embedded:!0}}></unraid-management-agent-remote-shares-card>`:B}
          ${this._activeTab===`unassigned`?R`<unraid-management-agent-unassigned-devices-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-unassigned-devices-card`,embedded:!0}}></unraid-management-agent-unassigned-devices-card>`:B}
          ${this._activeTab===`network`?R`<unraid-management-agent-network-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-network-card`,embedded:!0}}></unraid-management-agent-network-card>`:B}
          ${this._activeTab===`docker`?R`<unraid-management-agent-docker-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-docker-card`,embedded:!0}}></unraid-management-agent-docker-card>`:B}
          ${this._activeTab===`vms`?R`<unraid-management-agent-vm-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-vm-card`,embedded:!0}}></unraid-management-agent-vm-card>`:B}
          ${this._activeTab===`fans`?R`<unraid-management-agent-fans-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-fans-card`,embedded:!0}}></unraid-management-agent-fans-card>`:B}
          ${this._activeTab===`gpu`?R`<unraid-management-agent-gpu-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-gpu-card`,embedded:!0}}></unraid-management-agent-gpu-card>`:B}
          ${this._activeTab===`ups`?R`<unraid-management-agent-ups-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-ups-card`,embedded:!0}}></unraid-management-agent-ups-card>`:B}
          ${this._activeTab===`maintenance`?R`<unraid-management-agent-maintenance-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-maintenance-card`,embedded:!0}}></unraid-management-agent-maintenance-card>`:B}
          ${this._activeTab===`notifications`?R`<unraid-management-agent-notifications-card .hass=${this.hass} .config=${{...this.config,type:`custom:unraid-management-agent-notifications-card`,embedded:!0}}></unraid-management-agent-notifications-card>`:B}
        </div>
      </div>
      </ha-card>
    `}},editor:ls,name:`Unraid Unified Dashboard Card`,description:`All-in-one Unraid master card with tabbed overview, storage, ZFS, docker, UPS, and VM monitoring.`});