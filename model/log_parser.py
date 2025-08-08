import os
from drain3 import TemplateMiner
from drain3.file_persistence import FilePersistence
from drain3.template_miner_config import TemplateMinerConfig


class LogParser:
    def __init__(self):
        config = TemplateMinerConfig()
        config.load("drain3.ini")  # Ensure this file is in the working directory
        persistence = FilePersistence("drain3_state.bin")
        self.template_miner = TemplateMiner(persistence, config)

    def parse_file(self, file_path):
        parsed_logs = []
        line_id = 0

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_id += 1
                line = line.strip()
                if not line:
                    continue

                result = self.template_miner.add_log_message(line)

                if result is None or 'cluster_id' not in result:
                    continue

                cluster_id = result['cluster_id']
                template = result.get('template_mined', 'UNKNOWN_TEMPLATE')

                parsed_logs.append({
                    'line_number': line_id,
                    'raw_log': line,
                    'template': template,
                    'template_id': cluster_id,
                    'message': line  # Optional, can be customized
                })

        return parsed_logs

    def save_state(self):
        self.template_miner.persistence.save(self.template_miner.drain)

    def get_template_statistics(self):
        clusters = self.template_miner.drain.clusters
        return {
            'total_templates': len(clusters),
            'template_examples': [(c.cluster_id, c.get_template()) for c in clusters]
        }

    def reset_templates(self):
        self.template_miner.drain.reset_clusters()
        self.template_miner.persistence.save(self.template_miner.drain)
