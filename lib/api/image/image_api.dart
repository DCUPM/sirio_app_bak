import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import '../../constants/constants.dart' as cst;
import '../../adapters//user_hive_adapter.dart';
import '../../api/hivebox/hive_box_api.dart';

Future<UserHive> downloadAndSaveUserProfilePicture
    (String? imageUrl, UserHive user, String accessToken) async {
  try {
    if (imageUrl != null) {
      // Parse the image URL to a URI object
      Uri uri = Uri.parse(imageUrl);
      // Make an HTTP GET request to the image URL
      final response = await http.get(
          uri,
          headers: {
            cst.authHeader: '${cst.authTokenType} $accessToken'
          }
      );

      if (response.statusCode == 200) {
        // Get the image data from the response body
        final imageData = response.bodyBytes;

        // Save the image data in the `user` object's `profile.profile_picture` property
        user.profile.profile_picture = imageData;
        return user;
      } else {
        throw Exception('Failed to download the image. Http error: ${response.statusCode}');
      }
    } else {
      throw Exception('The imageUrl provided is null.');
    }
  } catch (e) {
    if (kDebugMode) {
      print('Error: $e');
    }
    rethrow;
  }
}

Future<void> downloadAndSaveImages(String endpointUrl, String accessToken)
async {
  try {
    final response = await http.get(
      Uri.parse(endpointUrl),
      headers: {
        cst.authHeader: '${cst.authTokenType} $accessToken',
      },
    );

    if (response.statusCode == 200) {
      // Parse the response data to extract image URLs
      final imageUrls = _parseImageUrls(response.body);

      // Save URLs in a Hive box
      await putInBox(
          boxName: cst.imageAndUrlBoxName,
          key: cst.imageUrlKey,
          value: imageUrls);

      // Download and save each image
      for (final imageUrl in imageUrls) {
        final imageData = await _downloadImage(imageUrl, accessToken);
        await putInBox(
            boxName: cst.imageAndUrlBoxName,
            key: imageUrl,
            value: imageData);
      }
    } else {
      throw Exception('Failed to download image URLs. Http error: ${response.statusCode}');
    }
  } catch (e) {
    if (kDebugMode) {
      print('Error: $e');
    }
    rethrow;
  }
}

List<String> _parseImageUrls(String responseBody) {
  try {
    final parsed = jsonDecode(responseBody) as Map<String, dynamic>;
    // Get the list of URLs from the "images" key
    final imageUrls = (parsed['images'] as List<dynamic>).cast<String>();

    // Prepend the base URL to each image URL
    final completeUrls = imageUrls.map((url) => cst.uriBase + url).toList();

    return completeUrls;
  } catch (e) {
    print('Error parsing image URLs: $e');
    throw Exception('Failed to parse image URLs from response');
  }
}

// Downloading an image
Future<Uint8List> _downloadImage(String imageUrl, String accessToken) async {
  final response = await http.get(
    Uri.parse(imageUrl),
    headers: {
      cst.authHeader: '${cst.authTokenType} $accessToken',
    },
  );

  if (response.statusCode == 200) {
    return response.bodyBytes;
  } else {
    throw Exception('Failed to download image. Http error: ${response.statusCode}');
  }
}

Future<List<String>> getAllImageUrls() async {
  return await getFromBox(boxName: cst.imageAndUrlBoxName, key: cst.imageUrlKey)
  as List<String>;
}

Future<Uint8List?> getImageData(String imageUrl) async {
  try {
    return await getFromBox(boxName: cst.imageAndUrlBoxName, key: imageUrl)
    as Uint8List?;
  } catch (error) {
    if (kDebugMode) {
      print('Error retrieving image data: $error');
    }
    return null;
  }
}
