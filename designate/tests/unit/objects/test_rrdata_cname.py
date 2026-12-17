# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.
from oslo_log import log as logging
import oslotest.base

from designate import exceptions
from designate import objects

LOG = logging.getLogger(__name__)


class RRDataCNAMETest(oslotest.base.BaseTestCase):
    def test_cname_record(self):
        recordset = objects.RecordSet(
            name='cname.example.org.', type='CNAME',
            records=objects.RecordList(objects=[
                objects.Record(data='server1.example.org.'),
            ])
        )

        recordset.validate()

        self.assertEqual('cname.example.org.', recordset.name)
        self.assertEqual('CNAME', recordset.type)

    def test_cname_rpz_records(self):
        for name in ('blocked.example.org.', '*.blocked.example.org.'):
            for data in ('.', '*.'):
                with self.subTest(name=name, data=data):
                    recordset = objects.RecordSet(
                        name=name, type='CNAME',
                        records=objects.RecordList(objects=[
                            objects.Record(data=data),
                        ])
                    )

                    recordset.validate()

                    self.assertEqual(name, recordset.name)
                    self.assertEqual(data, recordset.records[0].data)

    def test_cname_wildcard_name(self):
        recordset = objects.RecordSet(
            name='*.cname.example.org.', type='CNAME',
            records=objects.RecordList(objects=[
                objects.Record(data='server1.example.org.'),
            ])
        )

        recordset.validate()

        self.assertEqual('*.cname.example.org.', recordset.name)
        self.assertEqual('server1.example.org.', recordset.records[0].data)

    def test_cname_invalid_rpz_data(self):
        for data in ('*', '..', '*..', ' .', '*. ', '*.example.org.'):
            with self.subTest(data=data):
                recordset = objects.RecordSet(
                    name='blocked.example.org.', type='CNAME',
                    records=objects.RecordList(objects=[
                        objects.Record(data=data),
                    ])
                )

                self.assertRaises(exceptions.InvalidObject, recordset.validate)

    def test_cname_invalid_data(self):
        recordset = objects.RecordSet(
            name='cname.example.org.', type='CNAME',
            records=objects.RecordList(objects=[
                objects.Record(data='10'),
            ])
        )

        self.assertRaisesRegex(
            exceptions.InvalidObject,
            'Provided object does not match schema',
            recordset.validate
        )
