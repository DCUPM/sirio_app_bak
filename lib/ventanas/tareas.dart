import 'dart:convert';
import 'package:flutter/material.dart';
import '../constants/constants.dart' as cst;
import '../api/hivebox/hive_box_api.dart' as hb;
import 'package:http/http.dart' as http;


class Tareas extends StatefulWidget {
  @override
  _TareasState createState() => _TareasState();
}

class _TareasState extends State<Tareas> {
  late Future<List<Map<String, dynamic>>> _objectivesFuture;
  late Future<List<Map<String, dynamic>>> _punctualTasksFuture;
  Map<String, dynamic>? user;
  bool isLoading = true;
  bool _punctualExpanded = false;

  @override
  void initState() {
    super.initState();
    _objectivesFuture = _getListObjectivesTasks();
    _punctualTasksFuture = _getPunctualTasks();
    fetchUserData();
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

  Future<List<Map<String, dynamic>>> _getPunctualTasks() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriTasksList);
    final response = await http.get(
      url,
      headers: {cst.authHeader: '${cst.authTokenType} $token'},
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      final List<dynamic> punctual = (data['punctual_tasks'] as List<dynamic>?) ?? [];
      return punctual.map((t) => Map<String, dynamic>.from(t as Map)).toList();
    } else {
      throw Exception('Error: Failed to fetch tasks. Status code: ${response.statusCode}');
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
      if (mounted) {
        setState(() {
          _objectivesFuture = _getListObjectivesTasks();
          _punctualTasksFuture = _getPunctualTasks();
        });
      }
    } else {
      throw Exception('Error: Failed to deliver task. Status code: ${response.statusCode}');
    }
  }

  void _showConfirmationDialog(BuildContext context, Map<String, dynamic> task) {
    showDialog(
      context: context,
      builder: (BuildContext dialogContext) {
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
          content: SingleChildScrollView(
            child: Text(
              '¿Está seguro de que desea completar la tarea ${task['cabecera'] ?? ''}?',
              textAlign: TextAlign.center,
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
          ),
          actions: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext).pop();
                  },
                  child: Text(
                    'Cerrar',
                    style: TextStyle(fontFamily: 'Poppins'),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext).pop();
                    final rawId = task['id'];
                    final id = (rawId is int) ? rawId : int.tryParse(rawId?.toString() ?? '') ?? 0;
                    if (id > 0) _deliverTask(id);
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
    int id = user!['pk'];
    final userData = task['users']?[id.toString()];

    final hasDeliver = userData != null &&
        userData['deliver_date'] != null &&
        userData['deliver_date'].toString().isNotEmpty;
    final hasCompletion = userData != null &&
        userData['completion_date'] != null &&
        userData['completion_date'].toString().isNotEmpty;
    final hasRejection = userData != null &&
        userData['rejection_reason'] != null &&
        userData['rejection_reason'].toString().isNotEmpty;

    final isRejected = !hasDeliver && hasCompletion && hasRejection;
    final isCompleted = hasDeliver && hasCompletion && !hasRejection;
    final isPending = hasDeliver && !hasCompletion && !hasRejection;

    showDialog(
      context: context,
      builder: (BuildContext dialogContext) {
        final cuerpo = task['cuerpo'] ?? '';
        final puntos = task['puntos']?.toString() ?? '';

        final labelStyle = TextStyle(
          fontFamily: 'Poppins',
          fontSize: 16,
          fontWeight: FontWeight.w400,
          color: Colors.black,
        );
        final valueStyle = TextStyle(
          fontFamily: 'Poppins',
          fontSize: 16,
          fontWeight: FontWeight.w300,
          color: Colors.black,
        );

        final List<Widget> contentChildren = [
          RichText(
            textAlign: TextAlign.left,
            text: TextSpan(
              children: [
                TextSpan(text: 'Descripción: ', style: labelStyle),
                TextSpan(text: cuerpo, style: valueStyle),
              ],
            ),
          ),
          SizedBox(height: 10),
          RichText(
            textAlign: TextAlign.left,
            text: TextSpan(
              children: [
                TextSpan(text: 'Puntos: ', style: labelStyle),
                TextSpan(text: puntos, style: valueStyle),
              ],
            ),
          ),
        ];

        if (isRejected) {
          final reason = userData != null
              ? (userData['rejection_reason'] ?? '')
              : '';
          contentChildren.add(SizedBox(height: 12));
          contentChildren.add(Text(
            'Motivo de rechazo: ${reason.toString()}',
            textAlign: TextAlign.left,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 15,
              fontWeight: FontWeight.w300,
              color: Colors.red,
            ),
          ));
        }

        return AlertDialog(
          title: Center(
            child: Text(
              task['cabecera'] ?? '',
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                fontFamily: 'Poppins',
                color: Color(0xff2d3f69),
              ),
            ),
          ),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: contentChildren,
            ),
          ),
          actions: isPending || isCompleted
              ? [
            SizedBox(
              width: double.infinity,
              child: Center(
                child: TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext).pop();
                  },
                  child: Text(
                    'Cerrar',
                    style: TextStyle(fontFamily: 'Poppins'),
                  ),
                ),
              ),
            ),
            ]
              : isRejected
              ? [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext).pop();
                  },
                  child: Text(
                    'Cerrar',
                    style: TextStyle(fontFamily: 'Poppins'),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext).pop();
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
          ]
              : [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext).pop();
                  },
                  child: Text(
                    'Cerrar',
                    style: TextStyle(fontFamily: 'Poppins'),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext).pop();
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

  Future<void> fetchUserData() async {
    try {
      final response = await http.get(
        Uri.parse(cst.uriUser),
        headers: {cst.authHeader: '${cst.authTokenType} ${await _getToken()}'},
      );

      if (response.statusCode == 200) {
        setState(() {
          user = json.decode(response.body);
          isLoading = false;
        });
      } else {
        throw Exception('Error al cargar los datos del usuario');
      }
    } catch (e) {
      print(e);
      setState(() {
        isLoading = false;
      });
    }
  }

  Future<String> _getToken() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    return token;
  }

  Widget _buildTaskTile(Map<String, dynamic> task) {
    int id = user!['pk'];
    final userData = task['users']?[id.toString()];

    final hasDeliver = userData != null &&
        userData['deliver_date'] != null &&
        userData['deliver_date'].toString().isNotEmpty;
    final hasCompletion = userData != null &&
        userData['completion_date'] != null &&
        userData['completion_date'].toString().isNotEmpty;
    final hasRejection = userData != null &&
        userData['rejection_reason'] != null &&
        userData['rejection_reason'].toString().isNotEmpty;

    final isRejected = !hasDeliver && hasCompletion && hasRejection;
    final isCompleted = hasDeliver && hasCompletion && !hasRejection;
    final isPending = hasDeliver && !hasCompletion && !hasRejection;

    Icon? statusIcon;
    if (isRejected) {
      statusIcon = Icon(Icons.cancel, color: Colors.red);
    } else if (isCompleted) {
      statusIcon = Icon(Icons.check_circle, color: Colors.green);
    } else if (isPending) {
      statusIcon = Icon(Icons.hourglass_empty, color: Colors.orange);
    } else {
      statusIcon = null;
    }

    return ListTile(
      title: Text(
        task['cabecera'] ?? '',
        style: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
        ),
      ),
      trailing: statusIcon,
      onTap: () => _showTaskDetails(context, Map<String, dynamic>.from(task)),
    );
  }

  Widget _buildPuntualTaskItem(Map<String, dynamic> task) {
    if (user == null) {
      return const SizedBox.shrink(); // O un widget de carga/error
    }
    int id = user!['pk'];
    final userData = task['users']?[id.toString()];

    final hasDeliver = userData != null &&
        userData['deliver_date'] != null &&
        userData['deliver_date'].toString().isNotEmpty;
    final hasCompletion = userData != null &&
        userData['completion_date'] != null &&
        userData['completion_date'].toString().isNotEmpty;
    final hasRejection = userData != null &&
        userData['rejection_reason'] != null &&
        userData['rejection_reason'].toString().isNotEmpty;

    final isRejected = !hasDeliver && hasCompletion && hasRejection;
    final isCompleted = hasDeliver && hasCompletion && !hasRejection;
    final isPending = hasDeliver && !hasCompletion && !hasRejection;

    Icon? statusIcon;
    if (isRejected) {
      statusIcon = const Icon(Icons.cancel, color: Colors.red);
    } else if (isCompleted) {
      statusIcon = const Icon(Icons.check_circle, color: Colors.green);
    } else if (isPending) {
      statusIcon = const Icon(Icons.hourglass_empty, color: Colors.orange);
    }

    return ListTile(
      title: Text(task['cabecera'] ?? ''),
      subtitle: Text(task['cuerpo'] ?? ''),
      trailing: statusIcon,
      onTap: () => _showTaskDetails(context, task),
    );
  }

  Future<void> _completePuntualTask(Map<String, dynamic> task) async {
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
      body: jsonEncode({'task_id': task['id']}),
    );

    if (response.statusCode == 200) {
      setState(() {
        _punctualTasksFuture = _getPunctualTasks();
      });
    } else {
      throw Exception('Error: Failed to complete punctual task. Status code: ${response.statusCode}');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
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
          color: Colors.white,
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
            return ListView(
              children: [
                ...objectives.map((objective) {
                  final tasks = (objective['tasks'] as List<dynamic>?) ?? [];
                  return ExpansionTile(
                    title: Text(
                      objective['nombre'] ?? '',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                    children: tasks.map((task) => _buildTaskTile(Map<String, dynamic>.from(task as Map))).toList(),
                  );
                }).toList(),
                SizedBox(height: 20),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 0.0),
                  child: ExpansionTile(
                    key: PageStorageKey('punctual_tasks_expansion'),
                    title: Text(
                      'Tareas Puntuales',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                    initiallyExpanded: _punctualExpanded,
                    onExpansionChanged: (v) {
                      setState(() {
                        _punctualExpanded = v;
                      });
                    },
                    children: [
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 1.0, vertical: 8.0),
                        child: FutureBuilder<List<Map<String, dynamic>>>(
                          future: _punctualTasksFuture,
                          builder: (context, psnapshot) {
                            if (psnapshot.connectionState == ConnectionState.waiting) {
                              return Center(child: Padding(
                                padding: const EdgeInsets.all(8.0),
                                child: CircularProgressIndicator(),
                              ));
                            } else if (psnapshot.hasError) {
                              return Padding(
                                padding: const EdgeInsets.all(8.0),
                                child: Text('Error: ${psnapshot.error}', style: TextStyle(fontFamily: 'Poppins')),
                              );
                            } else if (!psnapshot.hasData || psnapshot.data!.isEmpty) {
                              return Padding(
                                padding: const EdgeInsets.all(8.0),
                                child: Text('No punctual tasks available', style: TextStyle(fontFamily: 'Poppins')),
                              );
                            } else {
                              final punctuals = psnapshot.data!;
                              return Column(
                                crossAxisAlignment: CrossAxisAlignment.stretch,
                                children: punctuals.map((t) => _buildPuntualTaskItem(Map<String, dynamic>.from(t))).toList(),
                              );
                            }
                          },
                        ),
                      ),
                    ],
                  ),
                ),
                SizedBox(height: 30),
              ],
            );
          }
        },
      ),
    );
  }
}
