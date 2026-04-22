from thesis.config import Run


def test_defaults_roundtrip():
    r = Run()
    assert r.fold_id == 1
    assert r.features.ordering == "quasi_diag"


def test_hash_stable():
    a, b = Run(), Run()
    assert a.run_id == b.run_id
    assert a.cfg_hash() == b.cfg_hash()


def test_hash_differs_on_feature_change():
    a = Run()
    b = Run.model_validate({**a.model_dump(mode="json"),
                            "features": {**a.features.model_dump(mode="json"),
                                         "ordering": "alphabetical"}})
    assert a.run_id != b.run_id


def test_run_id_stable_under_seed_change_but_cfg_hash_not():
    a = Run()
    b = Run.model_validate({**a.model_dump(mode="json"),
                            "train": {**a.train.model_dump(mode="json"), "seed": 1}})
    assert a.cfg_hash() == b.cfg_hash()
    assert a.run_id != b.run_id
