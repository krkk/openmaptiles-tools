from pathlib import Path
import json

from typing import Tuple, List

from openmaptiles.tileset import process_layers, Layer

class TaginfoSchema:
    def __init__(self, filename):
        self.filename = Path(filename)
        self.tags = []

    def do_layer(self, layer: Layer, is_tileset: bool) -> None:
        layer_type_to_object_types = {
            'point': 'node',
            'linestring': 'way',
            'polygon': 'area',
            'relation_member': 'relation',
        }
        layer_tags = {}

        for imposm_mapping in layer.imposm_mappings:
            for name, map_value in imposm_mapping['tables'].items():
                mapping = map_value.get('mapping')
                if not mapping:
                    continue
                for key, values in mapping.items():
                    for value in values:
                        if f'{key}={value}' not in layer_tags:
                            tag = { 'doc_url': "https://openmaptiles.org/schema/#" + layer.id, 'key': key }
                            if value != '__any__':
                                tag['value'] = value
                            layer_tags[f'{key}={value}'] = tag
                        obj = layer_tags[f'{key}={value}'].get('object_types', [])
                        obj.append(layer_type_to_object_types[map_value['type']])
                        layer_tags[f'{key}={value}']['object_types'] = obj

        self.tags += list(layer_tags.values())

    def run(self) -> int:
        process_layers(self.filename, self.do_layer)

        # https://wiki.openstreetmap.org/wiki/Taginfo/Projects
        root = {
            'data_format': 1,
            'project': {
                'name': 'OpenMapTiles',
                'description': 'The project turns the publicly available OpenStreetMap data into ready-to-use packages containing vector tiles for the whole planet, individual countries and major cities.',
                'project_url': 'https://openmaptiles.org/',
                'doc_url': 'https://openmaptiles.org/docs/',
                'contact_name': 'CHANGEME',
                'contact_email': 'CHANGEME',
            },
            'tags': self.tags,
        }

        print(json.dumps(root, indent=2))
        return 0

