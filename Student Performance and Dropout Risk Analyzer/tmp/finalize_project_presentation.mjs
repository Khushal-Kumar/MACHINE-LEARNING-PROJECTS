import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const skillDir = 'C:/Users/KHUSHAL KUMAR/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const projectDir = 'C:/Users/KHUSHAL KUMAR/OneDrive/Desktop/Smart Student Performance Analyzer';
const workspaceDir = projectDir;
const candidatePath = path.join(workspaceDir, 'tmp', 'project_presentation_axis_fixed.pptx');
const finalPath = 'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/Project_Presentation_Final.pptx';
const stagingDir = 'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/pptx-finalizer-receipt';
await fs.mkdir(stagingDir, { recursive: true });
const { finalizePresentation } = await import(pathToFileURL(path.join(skillDir, 'container_tools/artifact_tool_utils.mjs')).href);
const result = await finalizePresentation({
  workspaceDir,
  candidatePath,
  finalPath,
  pythonExecutable: 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
  integrityValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs: ['--expected-slide-size-emu', '12191695,6858000', '--validate-bullet-geometry', '--validate-heading-fit'],
  explicitTotalSlideCount: 19,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  fontPolicy: { basis: 'design', families: ['Aptos', 'Aptos Display', 'Calibri', 'Georgia'] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(stagingDir, 'Project_Presentation_Final.validation.json'),
});
console.log(JSON.stringify(result, null, 2));
