"""Finite hardware and adverse corner controls for ENTRY-PORT."""
import json
import math
import unittest
import ports


class PortsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = ports.report()

    def test_replay_and_finite_output(self):
        json.dumps(self.data,allow_nan=False)
        self.assertEqual(self.data,ports.report())

    def test_translated_windows_and_fixed_exit(self):
        for first in ports.CASES:
            pieces=ports.path(first)
            self.assertAlmostEqual(ports.service.point(pieces[-1],1)[0],6225)
            self.assertAlmostEqual(self.data['cases'][str(first)]['S_end_u_mm'],
                                   3838.541637282557+first-3100)
        for wall in ('cold','vacuum','warm'):
            a=self.data['cases']['3100']['stations']['barrel']['windows'][wall]['u_mm']
            b=self.data['cases']['3660']['stations']['barrel']['windows'][wall]['u_mm']
            self.assertEqual([round(y-x,9) for x,y in zip(a,b)],[560,560])

    def test_existing_and_shifted_slot_identity(self):
        for kind,count in [('ordinary',0),('barrel',6),('endcap',3)]:
            for first,row in [(3100,13),(3660,14),(3700,14)]:
                station=self.data['cases'][str(first)]['stations'][kind]
                self.assertEqual(station['boards_hit'],count)
                self.assertTrue(all(x.endswith(f'row{row}') for x in station['board_ids']))
                self.assertEqual(station['end_bath_boards_hit'],0)
                self.assertEqual(station['rings_hit'],[])
                self.assertTrue(station['pipes_hit'])

    def test_3700_corner_failure_retained(self):
        nominal=self.data['cases']['3660']['stations']['barrel']['corner_skin_mm']
        bad=self.data['cases']['3700']['stations']['barrel']['corner_skin_mm']
        self.assertGreater(nominal['vacuum_end'],20)
        self.assertLess(bad['vacuum_end'],0)

    def test_contact_bound_blocks_touch_and_clears_separation(self):
        p=[dict(start=(0.,0.,0.),length_mm=10.,turn=0.)]
        self.assertTrue(ports._contact(p,0,1,((0,0),(1,1),(5,5))))
        self.assertFalse(ports._contact(p,0,.9,((0,0),(1,1),(5,5))))


if __name__=='__main__':
    unittest.main()
