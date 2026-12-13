import { describe, expect, it } from 'vitest';
import { fail, ok } from '../src/index';

describe('Result', () => {
  it('distingue éxito y error', () => {
    expect(ok(1)).toEqual({ ok: true, value: 1 });
    expect(fail('sin datos')).toEqual({ ok: false, error: 'sin datos' });
  });
});
