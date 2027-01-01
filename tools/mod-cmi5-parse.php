<?php
// Runs mod_cmi5's own cmi5.xml parser (cmi5_package::parse_cmi5_xml) on a ZIP, as Moodle does on upload,
// and prints how many AUs (Start buttons) Moodle will show. Needs PHP with zip and simplexml, and a
// checkout of https://github.com/ByLightSDC/moodle-mod_cmi5 (ideally the version installed on your Moodle).
// Usage: php tools/mod-cmi5-parse.php path/to/moodle-mod_cmi5/classes/cmi5_package.php package.zip
define('MOODLE_INTERNAL', true);
class moodle_exception extends Exception { function __construct($code, $mod = '', $link = '', $a = null) { parent::__construct($code); } }
require $argv[1];
$zip = new ZipArchive();
if ($zip->open($argv[2]) !== true) { echo "cannot open zip\n"; exit(2); }
$xml = $zip->getFromName('cmi5.xml');   // mod_cmi5 reads only <tempdir>/cmi5.xml
if ($xml === false) { echo "Moodle error: cmi5xmlnotfound (cmi5.xml not found in the package) -> no activity, no Start button\n"; exit(1); }
$obj = (new ReflectionClass('mod_cmi5\\cmi5_package'))->newInstanceWithoutConstructor();
try { $s = $obj->parse_cmi5_xml($xml); }
catch (Exception $e) { echo "Moodle error: " . $e->getMessage() . " -> package rejected, no Start button\n"; exit(1); }
$n = count($s->aus);
echo "Moodle sees " . $n . " AU(s)" . ($n ? ", one Start button each for a Student:" : ": 'No assignable units found in this package.', no Start button") . "\n";
foreach ($s->aus as $au) echo "  - {$au->title} | moveOn {$au->moveoncriteria} | url {$au->url}\n";
exit($n ? 0 : 1);
