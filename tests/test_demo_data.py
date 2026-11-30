from cytonavigator.data import DEMO_DATASET, DEMO_LINEAGE
from cytonavigator.models import SessionWorkspace
from cytonavigator.services import WorkspaceService


def test_bundled_demo_loads_with_spatial_coordinates_and_valid_lineage(tmp_path):
    service = WorkspaceService(SessionWorkspace(root=tmp_path))
    summary = service.ingest_dataset(str(DEMO_DATASET), DEMO_DATASET.name)
    assert summary["n_cells"] > 1000
    assert summary["has_spatial"]
    lineage = service.ingest_lineage(str(DEMO_LINEAGE), DEMO_LINEAGE.name)
    assert lineage["valid"], lineage["errors"]
