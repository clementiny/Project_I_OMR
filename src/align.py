import cv2
import numpy as np
import matplotlib.pyplot as plt

# image alignment
# input: grayscale scanned image + template
def img_align(scanned_img, template_img, detector):
  # 1. find keypoints in both images: sift/orb
  if detector == "orb":
    max_num_features = 5000
    orb = cv2.ORB_create(max_num_features)
    keypoints1, descriptors1 = orb.detectAndCompute(scanned_img, None)
    keypoints2, descriptors2 = orb.detectAndCompute(template_img, None)

    #display
    scanned_img_display = cv2.drawKeypoints(scanned_img, keypoints1, outImage = np.array([]), color = (255,0,0), flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)

    template_img_display = cv2.drawKeypoints(template_img, keypoints2, outImage = np.array([]), color = (255,0,0), flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)

    plt.figure(figsize=[20,10])
    plt.subplot(121); plt.axis('off'); plt.imshow(scanned_img_display); plt.title("Scanned sheet");
    plt.subplot(122); plt.axis('off'); plt.imshow(template_img_display); plt.title("Template sheet");

  elif detector == "sift":
    sift = cv2.SIFT_create()
    keypoints1, descriptors1 = sift.detectAndCompute(scanned_img, None)
    keypoints2, descriptors2 = sift.detectAndCompute(template_img, None)

    scanned_img_display = cv2.drawKeypoints(scanned_img, keypoints1, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
    template_img_display = cv2.drawKeypoints(template_img, keypoints2, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)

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

  #find homography
  h, mask = cv2.findHomography(points1, points2, cv2.RANSAC)

  # 4. warp image
  #use homography to warp image
  height, width = template_img.shape[:2]
  scanned_img_reg = cv2.warpPerspective(scanned_img, h, (width, height))

  # Display results
  plt.figure(figsize=[20, 10])
  plt.subplot(121);plt.imshow(template_img);plt.axis("off");plt.title("Template sheet")
  plt.subplot(122);plt.imshow(scanned_img_reg);plt.axis("off");plt.title("Scanned sheet")
  return scanned_img_reg