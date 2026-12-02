import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const skill='C:/Users/KHUSHAL KUMAR/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const root='C:/Users/KHUSHAL KUMAR/OneDrive/Desktop/Smart Student Performance Analyzer';
const candidate=path.join(root,'tmp/presentation_v2/Project_Presentation_Fresh_candidate.pptx');
const final=path.join(root,'final_output/Project_Presentation_Fresh_Validated.pptx');
const stage=path.join(root,'tmp/presentation_v2/finalizer');
await fs.mkdir(stage,{recursive:true});
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const r=await finalizePresentation({
  workspaceDir:root,candidatePath:candidate,finalPath:final,
  pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
  explicitTotalSlideCount:18,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],
  fontPolicy:{basis:'design',families:['Aptos','Georgia']},verifyArtifactToolImport:true,
  receiptPath:path.join(stage,'Project_Presentation_Fresh.validation.json'),
});
console.log(JSON.stringify(r,null,2));
