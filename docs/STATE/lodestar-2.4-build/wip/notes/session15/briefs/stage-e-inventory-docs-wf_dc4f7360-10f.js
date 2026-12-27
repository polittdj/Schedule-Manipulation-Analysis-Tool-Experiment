export const meta = {
  name: 'stage-e-inventory-docs',
  description: 'Readers extract every stage E / stage F item from the LODESTAR build lead documents into JSONL on disk',
  phases: [{ title: 'Read', detail: 'one reader per document set, output on disk', model: 'sonnet' }],
}
const O = '/tmp/claude-0/s/563901153162/scratchpad/notes/inv'
const IDS = args && args.ids ? args.ids : ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9']
const SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    jsonl_path: { type: 'string' },
    files_path: { type: 'string' },
    files_on_list: { type: 'integer' },
    files_read_whole: { type: 'integer' },
    counts: { type: 'object', additionalProperties: { type: 'integer' } },
    json_validates: { type: 'boolean' },
    could_not_read: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['id', 'jsonl_path', 'files_on_list', 'files_read_whole', 'counts', 'json_validates', 'lead_ruling_needed'],
}
phase('Read')
const out = await parallel(IDS.map(id => () => agent(
  `You are reader ${id} of the LODESTAR 2.5.0 stage E inventory. Read the brief \`${O}/_BRIEF-INVENTORY.md\` WHOLE first and follow it exactly. ` +
  `Your id is ${id}. Your file list is \`${O}/assign/${id}.txt\`. Your outputs are \`${O}/${id}.jsonl\` and \`${O}/${id}.files.txt\`. ` +
  `If \`${O}/${id}.jsonl\` already exists, a predecessor was stopped: read \`${O}/${id}.files.txt\`, keep what is there, and continue with the files not yet listed. ` +
  `Read every file on your list whole, in order; append items to the JSONL after each file. Do not summarise the documents in your answer: return only the structured fields ` +
  `(counts per category, paths, how many files were on your list and how many you read whole, whether the JSONL validates, anything you could not read, and lead_ruling_needed — an empty string unless the lead must rule now).`,
  { label: `inv:${id}`, phase: 'Read', model: 'sonnet', effort: 'high', schema: SCHEMA }
)))
return { readers: out.map((r, i) => r || { id: IDS[i], failed: true }) }
