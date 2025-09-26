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

    var startX = 0, startY = 0, isDown = false;

    function getRelativePct(evt){
      var r = previewImg.getBoundingClientRect();
      var x = (evt.clientX - r.left) / r.width; if(x < 0) x = 0; if(x > 1) x = 1;
      var y = (evt.clientY - r.top) / r.height; if(y < 0) y = 0; if(y > 1) y = 1;
      return { xPct: x*100, yPct: y*100 };
    }

    wrapper.addEventListener('mousedown', function(evt){
      console.log('Mouse down on:', evt.target);
      if(evt.target !== previewImg) {
        console.log('Not clicking on preview image, target:', evt.target);
        return;
      }
      console.log('Starting drag...');
      isDown = true;
      var p = getRelativePct(evt);
      startX = p.xPct; startY = p.yPct;
      draw.style.left = startX + '%';
      draw.style.top = startY + '%';
      draw.style.width = '0%';
      draw.style.height = '0%';
      draw.style.display = 'block';
      console.log('Draw box started at:', startX, startY);
      evt.preventDefault();
    });

    window.addEventListener('mousemove', function(evt){
      if(!isDown) return;
      var p = getRelativePct(evt);
      var w = p.xPct - startX;
      var h = p.yPct - startY;
      if(w < 0){ draw.style.left = (startX + w) + '%'; w = -w; }
      if(h < 0){ draw.style.top = (startY + h) + '%'; h = -h; }
      draw.style.width = w + '%';
      draw.style.height = h + '%';
    });

    window.addEventListener('mouseup', function(evt){
      if(!isDown) return;
      isDown = false;
      var r = draw.getBoundingClientRect();
      if(r.width < 6 || r.height < 6){ draw.style.display = 'none'; return; }

      // Locate an empty hotspot inline; if none, auto-add a new inline row
      function findRows(){ return document.querySelectorAll('[id^="pagehotspot_set-"]'); }
      var rows = findRows();
      var targetRow = null;
      for(var i = rows.length - 1; i >= 0; i--){
        var row = rows[i];
        var xInput = row.querySelector('input[id$="-x_pct"]');
        if(xInput && xInput.value === ''){ targetRow = row; break; }
      }
      if(!targetRow){
        var addBtn = document.querySelector('.add-row a, tr.add-row a');
        if(addBtn){ addBtn.click(); rows = findRows(); targetRow = rows[rows.length - 1]; }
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
    });
  });
})();


