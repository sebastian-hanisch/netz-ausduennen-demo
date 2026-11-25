"""Der blockweise Generator ist dieselbe Folge wie die Klasse SplitMix64 aus der Hausvorlage."""

import numpy as np

import adw_rng as R
import adw_scenario as S
from adw_zufall import BlockZufall, abgeleitet


def test_block_gleich_einzeln():
    einzeln = R.SplitMix64(987654321)
    soll = [einzeln.next_u64() for _ in range(300)]
    block = BlockZufall(987654321)
    ist = np.concatenate([block.u64(100), block.u64(7), block.u64(193)]).tolist()
    assert ist == soll


def test_gleichverteilt_wie_einzeln():
    einzeln = R.SplitMix64(5)
    assert BlockZufall(5).random(50).tolist() == [einzeln.random() for _ in range(50)]


def test_abgeleitete_seeds_sind_verschieden():
    werte = {abgeleitet(314, z, n) for z in range(1, 8) for n in range(50)}
    assert len(werte) == 350


def test_mess_und_abstimm_seeds_sind_getrennt():
    assert S.MESS_SEED != S.ABSTIMM_SEED
    zieh = {S.zieh_seed(S.MESS_SEED, k, i, c) for k in S.NETZ_SCHLUESSEL for i in range(40) for c in S.C_WERTE}
    assert len(zieh) == len(S.NETZ_SCHLUESSEL) * 40 * 4
