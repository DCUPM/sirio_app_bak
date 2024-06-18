import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

import '../../constants/constants.dart' as cst;
import '../hivebox/hive_box_api.dart' as hb_api;
import '../../adapters/events_hive_adapter.dart';

Future<void> fetchAndSaveEvents() async {
  final String accessToken = await hb_api.getFromBox(
    boxName: cst.tokenBoxName,
    key: cst.accessKey,
  );

  if (accessToken.isEmpty) {
    throw Exception('Missing access token. Please login first.');
  }

  final url = Uri.parse(cst.uriEventsList);
  final response = await http.get(url, headers: {cst.authHeader: '${cst.authTokenType} $accessToken'});

  if (response.statusCode == 200) {
    final dynamic data = jsonDecode(response.body);
    if (data is Map<String, dynamic> && data['events'] is List) {
      final List<dynamic> eventsJson = data['events'];
      final List<EventHive> events = eventsJson.map((eventJson) => EventHive.fromJson(eventJson)).toList();
      for (EventHive event in events) {
        await hb_api.putInBox(
            boxName: cst.eventsBoxName,
            key: event.id.toString(),
            value: event);
      }
      if (kDebugMode) {
        print('Fetched and saved events successfully.');
      }
    } else {
      throw Exception('Unexpected response format.');
    }
  } else {
    throw Exception('Failed to fetch events. Status code: ${response.statusCode}');
  }
}