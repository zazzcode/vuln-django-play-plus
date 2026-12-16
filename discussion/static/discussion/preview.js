const target = document.getElementById('sheet');
if (target && location.hash.length > 1) {
    target.innerHTML = decodeURIComponent(location.hash.slice(1));
}
