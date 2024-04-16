import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

import '../../constants/constants.dart' as cst;
import '../hivebox/hive_box_api.dart' as hb_api;
import '../../adapters/events_hive_adapter.dart'; // Assuming events adapter is here

Future<void> fetchAndSaveEvents() async {
  final String accessToken = await hb_api.getFromBox(
    boxName: cst.tokenBoxName,
    key: cst.accessKey,
  );

  if (accessToken.isEmpty) {
    throw Exception('Missing access token. Please login first.');
  }

  final url = Uri.parse(cst.uriEventsList); // Assuming the constant exists for events list
  final response = await http.get(url, headers: {cst.authHeader: '${cst.authTokenType} $accessToken'});

  if (response.statusCode == 200) {
    final dynamic data = jsonDecode(response.body); // Decode the response body
    if (data is List && data.isNotEmpty) {
      // Assuming the list contains event objects and is not empty
      final List<dynamic> eventsJson = data;
      final List<EventHive> events = eventsJson.map((eventJson) => EventHive.fromJson(eventJson)).toList();
      for (EventHive event in events) {
        await hb_api.putInBox(
            boxName: cst.eventsBoxName,
            key: event.id.toString(),
            value: event);
      }
    } else if (data.isEmpty) {
      if (kDebugMode) {
        print('No events found in the response.');
      }
    } else {
      throw Exception('Unexpected response format.');
    }
  } else {
    throw Exception('Failed to fetch events. Status code: ${response.statusCode}');
  }
}