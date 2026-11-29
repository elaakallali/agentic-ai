import { Component, input } from '@angular/core';
@Component({selector:'app-icon', standalone:true, template:`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path [attr.d]="paths[name()] || paths['arrow']" /></svg>`})
export class IconComponent {
  name = input('arrow');
  paths: Record<string,string> = {
    mic:'M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0V5ZM5 10v2a7 7 0 0 0 14 0v-2M12 19v3M8 22h8',
    stop:'M6 6h12v12H6V6Z',
    arrow:'M5 12h14m-6-6 6 6-6 6', plus:'M12 5v14M5 12h14',
    compass:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM16 8l-3 5-5 3 3-5 5-3Z',
    building:'M4 21V7h10v14M14 11h6v10M2 21h20M7 10h1m3 0h0m-4 4h1m3 0h0m-4 4h1m3 0h0M17 14h0m0 4h0',
    chat:'M21 11.5a8.5 8.5 0 0 1-8.5 8.5H3l2-5A8.5 8.5 0 1 1 21 11.5Z',
    pin:'M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0ZM14 10a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z',
    document:'M14 3H5v18h14V8l-5-5Zm0 0v5h5M8 12h8m-8 4h6',
    globe:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM3 12h18M12 3c4 5 4 13 0 18-4-5-4-13 0-18Z',
    send:'m3 3 19 9-19 9 4-9-4-9Zm4 9h15',
    close:'m6 6 12 12M6 18 18 6', reset:'M3 10a9 9 0 1 1 2 8M3 4v6h6',
    check:'m5 12 4 4L19 6', info:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM12 11v6m0-10h0',
    area:'M3 8V3h5m8 0h5v5m0 8v5h-5M8 21H3v-5M8 8h8v8H8V8Z',
  };
}
