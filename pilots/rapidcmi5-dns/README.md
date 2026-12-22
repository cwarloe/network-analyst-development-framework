# RapidCMI5 pilot

This pilot has one assignable unit, two slides, and one graded question. It uses synthetic DNS evidence in a short Tamarack Feed & Supply example. The ZIP containing this folder is course source. By Light's builder produces the cmi5 package in the build step below.

## Build

From this directory on a host with Docker and access to GitHub Container Registry, run the following in Bash. Use a fresh output directory.

```bash
output_dir="$(mktemp -d "$PWD/cmi5-output.XXXXXX")"
docker run --rm \
  --mount "type=bind,source=$PWD/course,target=/workspace/course,readonly" \
  --mount "type=bind,source=$output_dir,target=/output" \
  ghcr.io/bylightsdc/cmi5-builder:v0.28.0 build /workspace/course /output/player \
  --convert --course-meta /workspace/course/course_meta.yaml --zip /output/dns-pilot.zip
unzip -l "$output_dir/dns-pilot.zip"
```

The package should have a root-level `cmi5.xml` with one assignable unit, player files, and compiled course content. The source uses a reserved example domain as a pilot identifier. Keep the course identifier and AU structure stable between pilot revisions and verify the generated AU ID before testing an update.

## Moodle acceptance

Use a disposable Moodle course and a test learner. Record the exact Moodle release and installed versions of `mod_cmi5`, `local_rapidcmi5`, and `local_rangeos` before choosing a deployment path.

1. Import the generated package with `mod_cmi5`. Launch it as the test learner and check both slides.
2. Answer A on a fresh attempt, then answer B on a separate attempt. Inspect the scores and completion or satisfaction records. An incorrect answer should not satisfy the passing criterion. Verify the Moodle grade and the LMS/LRS result correspond to the correct learner and AU.
3. In a managed deployment test, record the activity ID, AU ID, and learner result. Deploy a copy with one text correction and the same course identity and AU structure. Verify the activity displays the corrected text and retains its original ID and learner result.
4. After the content gate passes, test one existing defensive RangeOS scenario in a separate pilot revision using By Light's AU mapping. Verify the test learner reaches the intended scenario.

## Upstream references

- [By Light course input and quiz syntax](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/apps/cmi5-builder/docs/course-input.md)
- [By Light Docker builder](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/apps/cmi5-builder/docs/docker.md)
- [Moodle deployment bridge](https://github.com/ByLightSDC/moodle-mod_rapidcmi5)
- [Moodle RangeOS integration](https://github.com/ByLightSDC/moodle-mod_rangeos)
