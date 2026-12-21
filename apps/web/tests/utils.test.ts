import { describe, expect, it } from 'vitest';
import { displayUrl, safeHref } from '../src/lib/utils/format';
import { pageWindow, totalPages } from '../src/lib/utils/pagination';

describe('pagination', () => {
  it('computes page counts with a floor of one', () => {
    expect(totalPages(0, 10)).toBe(1);
    expect(totalPages(21, 10)).toBe(3);
  });
  it('windows around the current page with gaps', () => {
    expect(pageWindow(1, 3)).toEqual([1, 2, 3]);
    expect(pageWindow(5, 10)).toEqual([1, null, 4, 5, 6, null, 10]);
    expect(pageWindow(2, 10)).toEqual([1, 2, 3, null, 10]);
  });
});

describe('url helpers', () => {
  it('only allows http(s) links', () => {
    expect(safeHref('https://a.com/x')).toBe('https://a.com/x');
    expect(safeHref('javascript:alert(1)')).toBeUndefined();
    expect(safeHref('not a url')).toBeUndefined();
  });
  it('shortens URLs for display', () => {
    expect(displayUrl('https://a.com/')).toBe('a.com');
    expect(displayUrl('https://a.com/p?q=1')).toBe('a.com/p?q=1');
  });
});
