import cv2
import numpy as np
import matplotlib.pyplot as plt

MIN_INLIERS = 20  # gia tri khoi dau, can chinh lai theo anh chup that


# khong can chinh duoc anh ve template
class AlignmentError(Exception):
  pass


# image alignment
# input: grayscale scanned image + template
# show=False: khong ve hinh trung gian (dung trong pipeline)
def img_align(scanned_img, template_img, detector, show=True):
  # 1. find keypoints in both images: sift/orb
  if detector == "orb":
    max_num_features = 5000
    orb = cv2.ORB_create(max_num_features)
    keypoints1, descriptors1 = orb.detectAndCompute(scanned_img, None)
    keypoints2, descriptors2 = orb.detectAndCompute(template_img, None)

    #display
    scanned_img_display = cv2.drawKeypoints(scanned_img, keypoints1, outImage = np.array([]), color = (255,0,0), flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)

    template_img_display = cv2.drawKeypoints(template_img, keypoints2, outImage = np.array([]), color = (255,0,0), flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)

    if show:
      plt.figure(figsize=[20,10])
      plt.subplot(121); plt.axis('off'); plt.imshow(scanned_img_display); plt.title("Scanned sheet");
      plt.subplot(122); plt.axis('off'); plt.imshow(template_img_display); plt.title("Template sheet");

  elif detector == "sift":
    sift = cv2.SIFT_create()
    keypoints1, descriptors1 = sift.detectAndCompute(scanned_img, None)
    keypoints2, descriptors2 = sift.detectAndCompute(template_img, None)

    scanned_img_display = cv2.drawKeypoints(scanned_img, keypoints1, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
    template_img_display = cv2.drawKeypoints(template_img, keypoints2, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)

  if descriptors1 is None:
    raise AlignmentError("khong tim thay dac trung nao trong anh")

  # 2. match keypoints
  # match features
  norm_type = cv2.NORM_L2 if detector == "sift" else cv2.NORM_HAMMING
  matcher = cv2.BFMatcher(norm_type)

  #convert to list for sorting bcs tuples are immutable
  matches = list(matcher.match(descriptors1, descriptors2, None))

  #sort matches by score
  matches.sort(key=lambda x: x.distance, reverse=False)

  #remove not so good matches
  numGoodMatches = int(len(matches) * 0.1)
  matches = matches[:numGoodMatches]

  # draw top matches
  if show:
    im_matches = cv2.drawMatches(scanned_img, keypoints1, template_img, keypoints2, matches, None)

    plt.figure(figsize=[40, 10])
    plt.imshow(im_matches)
    plt.axis("off")

  # 3. find homography
  #extract location of good matches
  points1 = np.zeros((len(matches), 2), dtype=np.float32)
  points2 = np.zeros((len(matches), 2), dtype=np.float32)

  for i, match in enumerate(matches):
    points1[i, :] = keypoints1[match.queryIdx].pt
    points2[i, :] = keypoints2[match.trainIdx].pt

  if len(matches) < 4:
    raise AlignmentError("qua it cap diem de tinh homography")

  #find homography
  h, mask = cv2.findHomography(points1, points2, cv2.RANSAC)
  if h is None:
    raise AlignmentError("khong tinh duoc homography")
  check_homography(h, points2[mask.ravel() == 1], template_img.shape)

  # 4. warp image
  #use homography to warp image
  height, width = template_img.shape[:2]
  scanned_img_reg = cv2.warpPerspective(scanned_img, h, (width, height))

  # Display results
  if show:
    plt.figure(figsize=[20, 10])
    plt.subplot(121);plt.imshow(template_img);plt.axis("off");plt.title("Template sheet")
    plt.subplot(122);plt.imshow(scanned_img_reg);plt.axis("off");plt.title("Scanned sheet")
  return scanned_img_reg


# RANSAC van co the tra ve homography sai, nen kiem tra truoc khi dung
# inliers: toa do tren template cua cac cap diem khop voi homography
def check_homography(h, inliers, template_shape):
  height, width = template_shape[:2]

  # 1. du nhieu cap diem dong y voi nhau
  if len(inliers) < MIN_INLIERS:
    raise AlignmentError(f"chi co {len(inliers)} cap diem khop, can {MIN_INLIERS}")

  # 2. cac cap diem trai deu ca 4 goc phan tu cua phieu
  right = inliers[:, 0] > width / 2
  bottom = inliers[:, 1] > height / 2
  if len(set(zip(right, bottom))) < 4:
    raise AlignmentError("cac cap diem khop khong trai deu tren phieu")

  # 3. chieu 4 goc template nguoc ve anh chup: phai la tu giac loi, khong lat guong
  # tich co huong cua 2 canh ke nhau cung duong o ca 4 goc
  try:
    inverse = np.linalg.inv(h)
  except np.linalg.LinAlgError:
    raise AlignmentError("homography khong hop le")
  corners = np.float32([[0, 0], [width, 0], [width, height], [0, height]])
  quad = cv2.perspectiveTransform(corners[None], inverse)[0]
  edges = np.roll(quad, -1, axis=0) - quad
  following = np.roll(edges, -1, axis=0)
  cross = edges[:, 0] * following[:, 1] - edges[:, 1] * following[:, 0]
  if not (cross > 0).all():
    raise AlignmentError("hinh dang phieu sau can chinh khong hop le")


# thu SIFT truoc, khong dat thi thu ORB
# output: (anh da can chinh, ten detector da dung)
def align(scanned_img, template_img):
  reasons = []
  for detector in ["sift", "orb"]:
    try:
      return img_align(scanned_img, template_img, detector, show=False), detector
    except AlignmentError as e:
      reasons.append(f"{detector}: {e}")
  raise AlignmentError("Khong can chinh duoc anh. Hay chup lai ro net, du 4 mep, dung mau phieu. "
                       f"({'; '.join(reasons)})")
