#!/usr/bin/env python3
"""Sprawdza handicap.bed: komplet pol dla kazdego poziomu + symulacja wzoru z FlatOut2.exe (0x472FC9-0x473651)."""
import json, re, subprocess, sys, tempfile, os
LUA, STOCK, MOD = sys.argv[1], sys.argv[2], sys.argv[3]
DUMP = r'''
local function num(v) return string.format("%.9g", v) end
local function dump(t)
  if type(t) == "table" then
    local s = "{" local first = true
    for k, v in pairs(t) do
      if not first then s = s .. "," end first = false
      s = s .. '"' .. tostring(k) .. '":' .. dump(v)
    end
    return s .. "}"
  end
  return num(t)
end
print(dump(Levels))
'''
def load(path, diff=None):
    src = open(path, encoding='latin-1').read()
    if diff:
        src, n = re.subn(r'(?m)^DIFFICULTY = \d+', 'DIFFICULTY = %d' % diff, src); assert n == 1
    with tempfile.NamedTemporaryFile('w', suffix='.lua', delete=False, encoding='latin-1') as f:
        f.write(src + DUMP)
    try: out = subprocess.run([LUA, f.name], capture_output=True, text=True)
    finally: os.unlink(f.name)
    assert out.returncode == 0 and not out.stderr, out.stderr
    return {int(k): v for k, v in json.loads(out.stdout).items()}
STATE = dict(ThrottleMax=3, ThrottleRange=3, TurnRange=2, TurboRangeAhead=2, TurboRangeBehind=2,
             ThrottleReduction=0, TurnScale=0, TurboAdjustAhead=0, TurboAdjustBehind=0)
EXTRA = dict(LoPosLimit=0, HiPosLimit=0, AIExtraTurboRange=2, AIExtraTurbo=2, CatchUpProfileRange=0,
             HandicapProfileRange=0, HandicapProfileSpeedLimit=0, SlideFrictionScale=0, BrakeFrictionScale=0, SpeedLimit=0)
def check(L):
    for i in range(0, 78):
        lv = L[i]; assert isinstance(lv['AirborneDelayMs'], (int, float))
        for name, spec in (('Racing', STATE), ('OffTrack', STATE), ('Airborne', STATE), ('Extra', EXTRA)):
            for f, n in spec.items():
                v = lv[name][f]
                if n: assert sorted(v) == [str(k) for k in range(1, n + 1)] and all(isinstance(x, (int, float)) for x in v.values()), (i, name, f, v)
                else: assert isinstance(v, (int, float)), (i, name, f, v)
        a, b = lv['Extra']['AIExtraTurboRange'].values(); assert a != b
        for st in ('Racing', 'OffTrack', 'Airborne'):
            a, b = lv[st]['TurboRangeBehind'].values(); assert a != b
            r = lv[st]['ThrottleRange']; assert r['1'] < r['2'] < r['3']
def ai(lv, d, state='Racing', mul=1.0):
    """d > 0: AI przed graczem (m). Zwraca (limit gazu, dodatkowe przyspieszenie)."""
    s, e = lv[state], lv['Extra']; g = lambda t, i: t[str(i)]
    turbo = 0.0; ah, be = s['TurboRangeAhead'], s['TurboRangeBehind']
    if d > g(ah, 1):
        turbo = s['TurboAdjustAhead'] * (1 if d > g(ah, 2) else (d - g(ah, 1)) / (g(ah, 2) - g(ah, 1)))
    elif -g(be, 1) > d:
        turbo = s['TurboAdjustBehind'] * (1 if -g(be, 2) > d else (abs(d) - g(be, 1)) / (g(be, 2) - g(be, 1)))
        r, x = e['AIExtraTurboRange'], e['AIExtraTurbo']
        if -d > g(r, 1):
            t = min(1, (-d - g(r, 1)) / (g(r, 2) - g(r, 1))); turbo = g(x, 1) * (1 - t) + g(x, 2) * t
    R, M = s['ThrottleRange'], s['ThrottleMax']; r = [g(R, i) * mul for i in (1, 2, 3)]; m = [g(M, i) for i in (1, 2, 3)]
    if d <= r[0]: thr = 1.0
    elif d > r[2]: thr = m[2] - s['ThrottleReduction']
    elif d > r[1]: t = (d - r[1]) / (r[2] - r[1]); thr = m[1] * (1 - t) + m[2] * t - s['ThrottleReduction']
    else: t = (d - r[0]) / (r[1] - r[0]); thr = m[0] * (1 - t) + m[1] * t - s['ThrottleReduction']
    return thr, turbo
stock = load(STOCK); mods = {k: load(MOD, k) for k in (1, 2, 3, 4)}
for k, L in mods.items(): check(L)
check_default = load(MOD); assert check_default == mods[2]
for L in mods.values():
    for d in (-150, -20, 30, 150):
        assert abs(ai(L[42], d)[0] - ai(stock[42], d)[0]) < 1e-6 and abs(ai(L[42], d)[1] - ai(stock[42], d)[1]) < 1e-6
D = (-250, -150, -50, -10, 0, 30, 100, 250)
easier = []
for k, L in mods.items():                       # nigdzie nie latwiej niz w oryginale
    for lv in range(0, 78):
        if lv != 42 and lv in stock:
            for d in range(-400, 401, 10):
                a, b = ai(L[lv], d), ai(stock[lv], d)
                if a[0] < b[0] - 1e-3 or a[1] < b[1] - 1e-3: easier.append((k, lv, d, [round(x, 3) for x in a], [round(x, 3) for x in b]))
print('latwiej niz oryginal:', len(easier), easier[:12])
assert not easier
for lv, label in ((1, 'Derby puchar 1 wyscig 1'), (11, 'Race puchar 1'), (35, 'Street puchar 7'), (72, 'pojedynczy Racing 1A')):
    print('\n%s (Levels[%d])   [gaz AI %% / dodatkowe przyspieszenie]' % (label, lv))
    print('%-14s limit m/s ' % 'AI wzgl. gracza' + ''.join('%11s' % ('%+dm' % d) for d in D))
    for nm, L in (('ORYGINAL', stock), ('1 TRUDNY', mods[1]), ('2 B.TRUDNY', mods[2]), ('3 MASAKRA', mods[3]), ('4 TEST', mods[4])):
        print('%-14s %8g  ' % (nm, L[lv]['Extra']['SpeedLimit']) + ''.join('%11s' % ('%d/%.1f' % (round(ai(L[lv], d)[0] * 100), ai(L[lv], d)[1])) for d in D))
for lv in (1, 11, 35): print('gracz stoi/rozbity, AI +100m, Levels[%d]:' % lv, ['%d%%' % round(ai(L[lv], 100, 'OffTrack')[0] * 100) for L in (stock, *mods.values())])
print('\nOK')
