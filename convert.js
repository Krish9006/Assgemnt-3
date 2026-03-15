import { convert } from 'md-to-pdf';
import fs from 'fs';

const renderPdf = async () => {
  try {
    const pdf = await convert({ path: 'script.md' }, { dest: 'Interview_Loom_Script_Final.pdf' });
    if (pdf) {
      console.log('Done');
    }
  } catch (err) {
    console.error(err);
  }
};

renderPdf();
