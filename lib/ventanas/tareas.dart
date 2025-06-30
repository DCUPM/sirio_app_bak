import 'dart:convert';
import 'package:flutter/material.dart';
import '../constants/constants.dart' as cst;
import '../api/hivebox/hive_box_api.dart' as hb;
import 'package:http/http.dart' as http;

class TareasScreen extends StatefulWidget {
  @override
  _TareasScreenState createState() => _TareasScreenState();
}

class _TareasScreenState extends State<TareasScreen> {
  late Future<List<Map<String, dynamic>>> _objectivesFuture;

  @override
  void initState() {
    super.initState();
    _objectivesFuture = _getListObjectivesTasks();
  }

  Future<List<Map<String, dynamic>>> _getListObjectivesTasks() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    final url = Uri.parse(cst.uriObjectivesTasksList);
    final response = await http.get(
        url, headers: {cst.authHeader: '${cst.authTokenType} $token'});
    if (response.statusCode == 200) {
      final dynamic data = jsonDecode(response.body);
      if (data is List) {
        return data.map((objective) => objective as Map<String, dynamic>).toList();
      } else {
        throw Exception('Error: Unexpected response format.');
      }
    } else {
      throw Exception(
          'Error: Failed to fetch objectives. Status code: ${response.statusCode}');
    }
  }

  void _deliverTask(int taskId) async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriDeliverTask);
    final response = await http.post(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({'task_id': taskId}),
    );

    if (response.statusCode == 200) {
      setState(() {
        // Actualizar el estado de la tarea en la lista
        _objectivesFuture = _getListObjectivesTasks();
      });
    } else {
      throw Exception('Error: Failed to deliver task. Status code: ${response.statusCode}');
    }
  }

  void _showConfirmationDialog(BuildContext context, Map<String, dynamic> task) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Center(
            child: Text(
              'Confirmación',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Color(0xff2d3f69),
              ),
            ),
          ),
          content: Text(
            '¿Está seguro de que desea completar la tarea ${task['cabecera']}?',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          actions: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop();
                  },
                  child: Text(
                    'Cancelar',
                    style: TextStyle(fontFamily: 'Poppins'),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop();
                    _deliverTask(task['id']);
                  },
                  child: Text(
                    'Confirmar',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      color: Colors.white,
                    ),
                  ),
                  style: TextButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                  ),
                ),
              ],
            ),
          ],
        );
      },
    );
  }

  void _showTaskDetails(BuildContext context, Map<String, dynamic> task) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Center(
            child: Text(
              task['cabecera'],
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                fontFamily: 'Poppins',
                color: Color(0xff2d3f69),
              ),
            ),
          ),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              Text(
                'Descripción: ${task['cuerpo']}',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 16,
                  fontWeight: FontWeight.w300,
                  color: Colors.black,
                ),
              ),
              SizedBox(height: 10),
              Text(
                'Puntos: ${task['puntos']}',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 16,
                  fontWeight: FontWeight.w300,
                  color: Colors.black,
                ),
              ),
            ],
          ),
          actions: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop();
                  },
                  child: Text(
                    'Cancelar',
                    style: TextStyle(fontFamily: 'Poppins'),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop();
                    _showConfirmationDialog(context, task);
                  },
                  child: Text(
                    'Completar',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      color: Colors.white,
                    ),
                  ),
                  style: TextButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                  ),
                ),
              ],
            ),
          ],
        );
      },
    );
  }

  Widget _buildTaskTile(Map<String, dynamic> task) {
    final userData = task['users']?['24'];
    final isPending = userData != null &&
        userData['deliver_date'] != null &&
        userData['completion_date'] == null;

    return ListTile(
      title: Text(
        task['cabecera']!,
        style: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
        ),
      ),
      subtitle: Text(
        task['cuerpo']!,
        style: TextStyle(
          fontFamily: 'Poppins',
        ),
      ),
      trailing: isPending
          ? Icon(Icons.hourglass_empty, color: Colors.orange)
          : null,
      onTap: () => _showTaskDetails(context, task),
    );
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      theme: ThemeData(
        fontFamily: 'Poppins',
      ),
      debugShowCheckedModeBanner: false,
      home: Scaffold(
        backgroundColor: Colors.white,
        appBar: AppBar(
          title: Text(
            'Objetivos y tareas',
            style: TextStyle(
              fontFamily: 'Poppins',
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
          centerTitle: true,
          backgroundColor: const Color(0xff2d3f69),
          iconTheme: IconThemeData(
            color: Colors.white, // Flecha de retroceso en blanco
          ),
          leading: IconButton(
            icon: Icon(Icons.arrow_back, color: Colors.white),
            onPressed: () {
              Navigator.pop(context);
            },
          ),
        ),
        body: FutureBuilder<List<Map<String, dynamic>>>(
          future: _objectivesFuture,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return Center(child: CircularProgressIndicator());
            } else if (snapshot.hasError) {
              return Center(child: Text('Error: ${snapshot.error}'));
            } else if (!snapshot.hasData || snapshot.data!.isEmpty) {
              return Center(child: Text('No objectives available'));
            } else {
              final objectives = snapshot.data!;
              return ListView.builder(
                itemCount: objectives.length,
                itemBuilder: (context, index) {
                  final objective = objectives[index];
                  final tasks = objective['tasks'] as List<dynamic>;
                  return ExpansionTile(
                    title: Text(
                      objective['nombre']!,
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                    children: tasks.map((task) {
                      return _buildTaskTile(task);
                    }).toList(),
                  );
                },
              );
            }
          },
        ),
      ),
    );
  }
}