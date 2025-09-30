(function(){
  function ready(fn){ if(document.readyState!='loading'){ fn(); } else { document.addEventListener('DOMContentLoaded', fn); } }

  ready(function(){
    // Look for the explicit preview first, then fallback
    var previewImg = document.querySelector('.field-image_preview img') || document.querySelector('.file-upload a + br + img, .file-upload img, .field-image img');
    if(!previewImg){ 
      console.log('No preview image found. Available images:', document.querySelectorAll('img'));
      return; 
    }
    console.log('Found preview image:', previewImg);

    // Wrap image for drawing overlay
    var wrapper = document.createElement('div');
    wrapper.className = 'page-image-preview';
    previewImg.parentNode.insertBefore(wrapper, previewImg);
    wrapper.appendChild(previewImg);

    var draw = document.createElement('div');
    draw.className = 'hs-draw';
    draw.style.display = 'none';
    wrapper.appendChild(draw);

    var tip = document.createElement('div');
    tip.className = 'hs-tip';
    tip.textContent = 'Tip: Click and drag to create a hotspot. A row will be auto-added and filled; we will focus the Article/Link field for you.';
    wrapper.parentNode.insertBefore(tip, wrapper.nextSibling);

    // Prevent native drag of the image interfering with selection
    previewImg.setAttribute('draggable', 'false');
    previewImg.style.userSelect = 'none';
    previewImg.style.webkitUserDrag = 'none';
    previewImg.style.webkitUserSelect = 'none';

    var startX = 0, startY = 0, isDown = false;

    function getRelativePct(evt){
      var r = previewImg.getBoundingClientRect();
      var x = (evt.clientX - r.left) / r.width; if(x < 0) x = 0; if(x > 1) x = 1;
      var y = (evt.clientY - r.top) / r.height; if(y < 0) y = 0; if(y > 1) y = 1;
      return { xPct: x*100, yPct: y*100 };
    }

    function isClickOnImageArea(target){
      return target === previewImg || target === wrapper || target === draw;
    }

    function getClientPoint(evt){
      if(evt.touches && evt.touches.length){
        return { clientX: evt.touches[0].clientX, clientY: evt.touches[0].clientY };
      }
      return { clientX: evt.clientX, clientY: evt.clientY };
    }

    function onDown(evt){
      var tgt = evt.target;
      if(!isClickOnImageArea(tgt)){
        return;
      }
      isDown = true;
      var point = getClientPoint(evt);
      var fakeEvt = { clientX: point.clientX, clientY: point.clientY };
      var p = getRelativePct(fakeEvt);
      startX = p.xPct; startY = p.yPct;
      draw.style.left = startX + '%';
      draw.style.top = startY + '%';
      draw.style.width = '0%';
      draw.style.height = '0%';
      draw.style.display = 'block';
      evt.preventDefault();
    }

    wrapper.addEventListener('mousedown', onDown);
    draw.addEventListener('mousedown', onDown);
    previewImg.addEventListener('mousedown', onDown);
    wrapper.addEventListener('touchstart', onDown, { passive: false });
    draw.addEventListener('touchstart', onDown, { passive: false });
    previewImg.addEventListener('touchstart', onDown, { passive: false });
    

    function onMove(evt){
      if(!isDown) return;
      if(evt.cancelable) evt.preventDefault();
      var point = getClientPoint(evt);
      var fakeEvt = { clientX: point.clientX, clientY: point.clientY };
      var p = getRelativePct(fakeEvt);
      var w = p.xPct - startX;
      var h = p.yPct - startY;
      if(w < 0){ draw.style.left = (startX + w) + '%'; w = -w; }
      if(h < 0){ draw.style.top = (startY + h) + '%'; h = -h; }
      draw.style.width = w + '%';
      draw.style.height = h + '%';
    }
    window.addEventListener('mousemove', onMove);
    window.addEventListener('touchmove', onMove, { passive: false });

    function onUp(){
      if(!isDown) return;
      isDown = false;
      var r = draw.getBoundingClientRect();
      if(r.width < 6 || r.height < 6){ draw.style.display = 'none'; return; }

      // Locate a visible, non-template hotspot inline; if none, auto-add a new inline row
      function getInlineGroup(){ return document.getElementById('pagehotspot_set-group') || document; }
      function findRows(){ 
        var scope = getInlineGroup();
        return Array.prototype.slice.call(scope.querySelectorAll('tr.form-row'))
          .filter(function(tr){ return !tr.classList.contains('empty-form'); });
      }
      var rows = findRows();
      var targetRow = null;
      for(var i = rows.length - 1; i >= 0; i--){
        var row = rows[i];
        var xInput = row.querySelector('input[id$="-x_pct"]');
        if(xInput && xInput.value === ''){ targetRow = row; break; }
      }
      if(!targetRow){
        var addBtn = (getInlineGroup().querySelector('.add-row a')) || document.querySelector('.add-row a, tr.add-row a');
        if(addBtn){ 
          addBtn.click(); 
          // After clicking add, the last non-template row will be our target
          rows = findRows(); 
          targetRow = rows[rows.length - 1]; 
        }
      }
      if(!targetRow){ draw.style.display = 'none'; return; }

      function setValue(suffix, val){
        var inp = targetRow.querySelector('input[id$="-' + suffix + '"]');
        if(inp){ 
          var roundedVal = Math.max(0, Math.min(100, Math.round(val * 100) / 100));
          inp.value = roundedVal;
          inp.style.backgroundColor = '#ffffcc'; // Highlight to show it was filled
          setTimeout(function(){ inp.style.backgroundColor = ''; }, 1000);
          inp.dispatchEvent(new Event('input', { bubbles: true })); 
          inp.dispatchEvent(new Event('change', { bubbles: true })); 
          console.log('Set ' + suffix + ' to:', roundedVal);
        }
      }

      // Compute values relative to image size
      var imgRect = previewImg.getBoundingClientRect();
      var boxRect = draw.getBoundingClientRect();
      var xPct = ((boxRect.left - imgRect.left) / imgRect.width) * 100;
      var yPct = ((boxRect.top - imgRect.top) / imgRect.height) * 100;
      var wPct = (boxRect.width / imgRect.width) * 100;
      var hPct = (boxRect.height / imgRect.height) * 100;

      setValue('x_pct', xPct);
      setValue('y_pct', yPct);
      setValue('w_pct', wPct);
      setValue('h_pct', hPct);

      // Focus a reasonable field to continue (article or link_url)
      var articleSelect = targetRow.querySelector('select[id$="-article"]');
      var linkInput = targetRow.querySelector('input[id$="-link_url"]');
      (articleSelect || linkInput || targetRow).focus();

      // Keep the visual box for feedback briefly
      setTimeout(function(){ draw.style.display = 'none'; }, 500);
    }
    window.addEventListener('mouseup', onUp);
    window.addEventListener('touchend', onUp);
  });
})();


