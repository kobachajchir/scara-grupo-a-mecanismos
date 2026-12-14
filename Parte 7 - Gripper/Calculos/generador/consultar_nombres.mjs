import {Workbook} from '@oai/artifact-tool';
const wb=Workbook.create();
console.log(wb.help('defined names',{search:'defined|named',include:'index,examples,notes',maxChars:3500}).ndjson);
