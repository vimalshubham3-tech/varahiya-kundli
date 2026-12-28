<?php
// Wrong/unknown extensionless address: send to the closest real page, else to home.
$p = isset($_GET['p']) ? $_GET['p'] : '';
$p = strtolower(trim(preg_replace('~[^a-zA-Z0-9_\-/]~', '', $p), '/'));
$q = isset($_SERVER['QUERY_STRING']) ? preg_replace('~(^|&)p=[^&]*~', '', $_SERVER['QUERY_STRING']) : '';
$q = ltrim($q, '&');
$dir = __DIR__;
$cand = array();
foreach (glob($dir . '/*.html') as $f) { $cand[basename($f, '.html')] = basename($f); }
foreach (glob($dir . '/*', GLOB_ONLYDIR) as $d) { if (is_file($d . '/index.html')) { $cand[basename($d)] = basename($d) . '/'; } }
$best = ''; $bd = 99; $tie = false;
$last = $p;
if (strpos($p, '/') !== false) { $parts = explode('/', $p); $last = $parts[0]; }
if ($last !== '' && strlen($last) <= 40) {
  foreach ($cand as $n => $target) {
    if (strpos($n, 'vjadmin') === 0 || strpos($n, 'yuva-') === 0 || strpos($n, 'google') === 0) continue;
    $d = levenshtein(strtolower($n), $last);
    if ($d < $bd) { $bd = $d; $best = $target; $tie = false; } elseif ($d == $bd) { $tie = true; }
  }
}
$max = (strlen($last) >= 5) ? 2 : 1;
$to = '/';
if ($best !== '' && !$tie && $bd <= $max) { $to = '/' . $best; }
if ($q !== '') { $to .= (strpos($to, '?') === false ? '?' : '&') . $q; }
header('Cache-Control: no-store');
header('Location: ' . $to, true, 302);
exit;
