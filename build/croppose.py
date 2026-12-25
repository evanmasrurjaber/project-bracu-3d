"""Adds a camera to a poses file that looks through a part of a fitted photo:  croppose.py poses.json name fit.npy W H x0 y0 x1 y1"""
import sys, json, numpy as np; from pose import proj3, ray3
f, name, npy, *v = sys.argv[1:]; W, H, x0, y0, x1, y1 = map(float, v); q = np.load(npy); q = np.r_[q, np.zeros(10-len(q))]; w, h = x1-x0, y1-y0
c = np.array([(x0+x1)/2, (y0+y1)/2]); d = ray3(q, W, H, [c])[0]; P = q[:3]+d*100; e = ray3(q, W, H, [c+[50, 0]])[0]; P2 = q[:3]+e*100        # lens bend: match place and scale at the middle of the crop
q0 = q.copy(); q0[9] = 0; a, b = proj3(q0, [P, P2], W, H); s = 50/np.linalg.norm(b-a); fw = q[6]*W*s; pc = np.array([W/2+q[7]*W, H/2+q[8]*W]); pc = c-(a-pc)*s
D = json.load(open(f)); D[name] = [[*q[:6].tolist(), fw/w, (pc[0]-x0-w/2)/w, (pc[1]-y0-h/2)/w], int(w), int(h)]; json.dump(D, open(f, 'w'))
