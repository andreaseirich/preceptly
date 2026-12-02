/* Disables "send" until confirmed and after edits. The server checks both on its own. */
(function () {
  var form = document.querySelector('[data-ai-preview]');
  if (!form) return;
  var send = form.querySelector('[data-ai-send]');
  var box = form.querySelector('#id_confirm');
  var hint = form.querySelector('[data-ai-changed]');
  var inputs = form.querySelectorAll('[data-ai-input]');
  function changed() {
    return Array.prototype.some.call(inputs, function (el) { return el.value !== el.defaultValue; });
  }
  function update() {
    var dirty = changed();
    hint.hidden = !dirty;
    box.disabled = dirty;
    if (dirty) box.checked = false;
    send.disabled = dirty || !box.checked;
  }
  box.addEventListener('change', update);
  Array.prototype.forEach.call(inputs, function (el) { el.addEventListener('input', update); });
  window.addEventListener('pageshow', update);
  update();
})();
