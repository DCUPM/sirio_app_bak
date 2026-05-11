import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;

class CompletarTareasScreen extends StatefulWidget {
  @override
  _CompletarTareasScreenState createState() => _CompletarTareasScreenState();
}

class _CompletarTareasScreenState extends State<CompletarTareasScreen> {
  List<dynamic> normalTasks = [];
  List<dynamic> punctualTasks = [];
  List<dynamic> events = [];
  bool isLoading = true;

  TextEditingController? _rejectReasonController;

  @override
  void initState() {
    super.initState();
    fetchTasks();
  }

  @override
  void dispose() {
    _rejectReasonController?.dispose();
    super.dispose();
  }


  Future<void> fetchTasks() async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final url = Uri.parse(
          '${cst.uriTasksList}?show_profile=true&state=delivered');
      final response = await http.get(
          url, headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        if (!mounted) return;
        setState(() {
          normalTasks = (data['normal_tasks'] as List?) ?? [];
          punctualTasks = (data['punctual_tasks'] as List?) ?? [];
          events = (data['events'] as List?) ?? [];
          isLoading = false;
        });
      } else {
        throw Exception('Error al obtener las tareas');
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        isLoading = false;
      });
      print(e);
    }
  }

  Future<bool> _completeOrRejectTask(int taskId, int userId, {String? rejectionReason}) async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }

      final url = Uri.parse(cst.uriCompleteTask);
      final body = {
        "task_id": taskId,
        "user_id": userId,
        if (rejectionReason != null && rejectionReason.trim().isNotEmpty)
          "rejection_reason": rejectionReason.trim(),
      };

      final response = await http.post(
        url,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: json.encode(body),
      );

      if (response.statusCode >= 200 && response.statusCode < 300) {
        return true;
      } else {
        print('Error API complete/reject: ${response.statusCode} ${response.body}');
        return false;
      }
    } catch (e) {
      print(e);
      return false;
    }
  }

  Future<bool?> _showRejectReasonDialog(BuildContext parentContext, int taskId, int userId, String kind, String itemTitle, String studentName) async {
    _rejectReasonController ??= TextEditingController();
    String? errorText;
    final controller = _rejectReasonController!;

    final dynamic result = await showDialog(
      context: parentContext,
      useRootNavigator: true,
      builder: (dialogContext) {
        return StatefulBuilder(
          builder: (contextSB, setState) {
            return AlertDialog(
              title: Text(
                'Introduce los motivos de rechazo',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontWeight: FontWeight.bold,
                  color: Color(0xff2d3f69),
                ),
              ),
              content: SingleChildScrollView(
                child: ConstrainedBox(
                  constraints: BoxConstraints(
                    maxHeight: MediaQuery.of(dialogContext).size.height * 0.45,
                  ),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      TextField(
                        controller: controller,
                        autofocus: true,
                        keyboardType: TextInputType.multiline,
                        maxLines: 4,
                        decoration: InputDecoration(
                          hintText: 'Escribe el motivo...',
                          hintStyle: TextStyle(fontFamily: 'Poppins'),
                          errorText: errorText,
                          border: OutlineInputBorder(),
                        ),
                        style: TextStyle(fontFamily: 'Poppins'),
                      ),
                    ],
                  ),
                ),
              ),
              actionsPadding: const EdgeInsets.fromLTRB(0.0, 8.0, 12.0, 8.0),
              actionsAlignment: MainAxisAlignment.spaceBetween,
              actions: [
                Padding(
                  padding: const EdgeInsets.only(left: 8.0),
                  child: ElevatedButton(
                    onPressed: () {
                      if (controller.text.trim().isEmpty) {
                        setState(() {
                          errorText = 'Es obligatorio rellenar el motivo';
                        });
                        return;
                      }

                      Navigator.of(dialogContext, rootNavigator: true).pop({
                        'action': 'confirm',
                        'text': controller.text.trim(),
                      });
                    },
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xff2d3f69),
                    ),
                    child: Text(
                      'Enviar',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        color: Colors.white,
                      ),
                    ),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext, rootNavigator: true).pop(null);
                  },
                  child: Text(
                    'Cerrar',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      color: Colors.grey[700],
                    ),
                  ),
                ),
              ],
            );
          },
        );
      },
    );

    if (!mounted) return null;

    if (result == null) {
      controller.clear();
      return null;
    }

    if (result is Map && result['action'] == 'confirm') {
      final String text = result['text'] ?? '';
      final articleLower = (kind.toLowerCase() == 'evento') ? 'el' : 'la';
      final confirm = await showDialog<bool>(
        context: parentContext,
        builder: (confirmCtx) {
          return AlertDialog(
            title: Text(
              'Confirmar rechazo',
              textAlign: TextAlign.center,
              style: TextStyle(
                fontFamily: 'Poppins',
                fontWeight: FontWeight.bold,
                color: Color(0xff2d3f69),
              ),
            ),
            content: Text(
              '¿Está seguro de que desea rechazar $articleLower $kind "$itemTitle" del alumno $studentName con el motivo de rechazo "$text"?',
              textAlign: TextAlign.center,
              style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
            ),
            actionsPadding: const EdgeInsets.fromLTRB(0.0, 8.0, 12.0, 8.0),
            actionsAlignment: MainAxisAlignment.spaceBetween,
            actions: [
              Padding(
                padding: const EdgeInsets.only(left: 8.0),
                child: TextButton(
                  onPressed: () => Navigator.of(confirmCtx).pop(true),
                  style: TextButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                    foregroundColor: Colors.white,
                  ),
                  child: Text('Confirmar'),
                ),
              ),
              TextButton(
                onPressed: () => Navigator.of(confirmCtx).pop(false),
                child: Text('Cancelar', style: TextStyle(color: Colors.grey[700])),
              ),
            ],
          );
        },
      );

      if (confirm != true) {
        controller.clear();
        return null;
      }

      final success = await _completeOrRejectTask(
        taskId,
        userId,
        rejectionReason: text,
      );

      if (success) {
        final articleCap = articleLower[0].toUpperCase() + articleLower.substring(1);
        await showDialog(
          context: parentContext,
          builder: (succCtx) {
            return AlertDialog(
              title: Text(
                'Éxito',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontWeight: FontWeight.bold,
                  color: Color(0xff2d3f69),
                ),
              ),
              content: Text(
                '$articleCap $kind "$itemTitle" del alumno $studentName se ha rechazado correctamente.',
                textAlign: TextAlign.center,
                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
              ),
              actions: [
                TextButton(
                  onPressed: () => Navigator.of(succCtx).pop(),
                  child: Text('Aceptar'),
                ),
              ],
            );
          },
        );

        controller.clear();
        return true;
      } else {
        ScaffoldMessenger.of(parentContext).showSnackBar(
          SnackBar(content: Text('Error al enviar el rechazo')),
        );
        controller.clear();
        return false;
      }
    }

    controller.clear();
    return null;
  }

  Widget _buildTaskExpansion(Map<String, dynamic> task) {
    final profile = (task['users'] is Map && (task['users'] as Map).isNotEmpty)
        ? (task['users'] as Map).values.first['profile']
        : null;
    final int? taskId = task['id'] is int ? task['id'] : int.tryParse(task['id'].toString());
    final int? userId = profile != null ? (profile['id'] is int ? profile['id'] : int.tryParse(profile['id'].toString())) : null;

    return ExpansionTile(
      title: Padding(
        padding: const EdgeInsets.only(left: 16.0),
        child: Text(
          task['cabecera'] ?? 'Sin título',
          style: TextStyle(
            fontSize: 18,
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: const Color(0xff2d3f69),
          ),
        ),
      ),
      children: [
        Padding(
          padding: const EdgeInsets.only(left: 30.0, top: 8.0, bottom: 8.0),
          child: Align(
            alignment: Alignment.centerLeft,
            child: GestureDetector(
              onTap: () async {
                if (taskId == null || userId == null) return;

                final result = await showDialog(
                  context: context,
                  builder: (BuildContext dialogContext) {
                    return AlertDialog(
                      title: Text(
                        'Completar tarea',
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontWeight: FontWeight.bold,
                          color: Color(0xff2d3f69),
                        ),
                      ),
                      content: Column(
                        mainAxisSize: MainAxisSize.min,
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Wrap(
                            children: [
                              const Text(
                                'Alumno: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            children: [
                              const Text(
                                'Tarea: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${task['cabecera']}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            children: [
                              const Text(
                                'Descripción: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${task['cuerpo']}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                        ],
                      ),
                      actionsPadding: const EdgeInsets.symmetric(horizontal: 0.0, vertical: 8.0),
                      actions: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Padding(
                              padding: const EdgeInsets.only(left: 12.0),
                                child: ElevatedButton(
                                        onPressed: () async {
                                              final studentFullName = '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}'.trim();
                                              final itemTitle = task['cabecera'] ?? '';
                                              Navigator.of(dialogContext).pop({
                                                'action': 'request_accept',
                                                'taskId': taskId,
                                                'userId': userId,
                                                'itemTitle': itemTitle,
                                                'studentFullName': studentFullName,
                                              });
                                            },
                                    style: ElevatedButton.styleFrom(
                                      backgroundColor: const Color(0xff2d3f69),
                                    ),
                                    child: Text(
                                      'Aceptar',
                                      style: TextStyle(
                                        fontFamily: 'Poppins',
                                        color: Colors.white,
                                      ),
                                    ),
                                  ),
                            ),
                            TextButton(
                              onPressed: () {
                                Navigator.of(dialogContext).pop('reject');
                              },
                              child: Text(
                                'Rechazar',
                                style: TextStyle(fontFamily: 'Poppins'),
                              ),
                            ),
                          ]
                        )
                      ],
                    );
                  },
                );

                if (!mounted) return;

                if (result == 'reject') {
                  final studentFullName = '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}'.trim();
                  final sent = await _showRejectReasonDialog(context, taskId, userId, 'tarea', task['cabecera'] ?? '', studentFullName);
                  if (sent == true && mounted) {
                    setState(() {
                      normalTasks.removeWhere((t) => t['id'] == taskId);
                    });
                  }
                } else if (result is Map && result['action'] == 'request_accept') {
                  final String itemTitle = result['itemTitle'] ?? '';
                  final String studentFullName = result['studentFullName'] ?? '';
                  final confirm = await showDialog<bool>(
                    context: context,
                    builder: (confirmCtx) {
                      return AlertDialog(
                        title: Text(
                          'Confirmar',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontWeight: FontWeight.bold,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        content: Text(
                          '¿Está seguro de que desea completar la tarea "$itemTitle" del alumno $studentFullName?',
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                        ),
                        actionsPadding: const EdgeInsets.fromLTRB(0.0, 8.0, 12.0, 8.0),
                        actionsAlignment: MainAxisAlignment.spaceBetween,
                        actions: [
                          Padding(
                            padding: const EdgeInsets.only(left: 8.0),
                            child: TextButton(
                              onPressed: () => Navigator.of(confirmCtx).pop(true),
                              style: TextButton.styleFrom(
                                backgroundColor: const Color(0xff2d3f69),
                                foregroundColor: Colors.white,
                              ),
                              child: Text('Confirmar'),
                            ),
                          ),
                          TextButton(
                            onPressed: () => Navigator.of(confirmCtx).pop(false),
                            child: Text('Cancelar', style: TextStyle(color: Colors.grey[700])),
                          ),
                        ],
                      );
                    },
                  );

                  if (confirm != true) return;

                  final success = await _completeOrRejectTask(result['taskId'], result['userId']);
                  if (success) {
                    await showDialog(
                      context: context,
                      builder: (succCtx) {
                        return AlertDialog(
                          title: Text(
                            'Éxito',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              fontFamily: 'Poppins',
                              fontWeight: FontWeight.bold,
                              color: Color(0xff2d3f69),
                            ),
                          ),
                          content: Text(
                            'La tarea "$itemTitle" del alumno $studentFullName se ha completado correctamente.',
                            textAlign: TextAlign.center,
                            style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                          ),
                          actions: [
                            TextButton(
                              onPressed: () => Navigator.of(succCtx).pop(),
                              child: Text('Aceptar'),
                            ),
                          ],
                        );
                      },
                    );

                    if (mounted) {
                      setState(() {
                        normalTasks.removeWhere((t) => t['id'] == result['taskId']);
                      });
                    }
                  } else {
                    await showDialog(
                      context: context,
                      builder: (errCtx) {
                        return AlertDialog(
                          title: Text('Error', style: TextStyle(fontFamily: 'Poppins', fontWeight: FontWeight.bold, color: Color(0xff2d3f69))),
                          content: Text('Error al completar la tarea', style: TextStyle(fontFamily: 'Poppins')),
                          actions: [
                            TextButton(onPressed: () => Navigator.of(errCtx).pop(), child: Text('Aceptar')),
                          ],
                        );
                      },
                    );
                  }
                }
              },
              child: Text(
                '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}',
                style: TextStyle(
                  fontSize: 18,
                  fontFamily: 'Poppins',
                  color: Color(0xff2d3f69),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildPunctualTaskExpansion(Map<String, dynamic> task) {
    final profile = (task['users'] is Map && (task['users'] as Map).isNotEmpty)
        ? (task['users'] as Map).values.first['profile']
        : null;
    final int? taskId = task['id'] is int ? task['id'] : int.tryParse(task['id'].toString());
    final int? userId = profile != null ? (profile['id'] is int ? profile['id'] : int.tryParse(profile['id'].toString())) : null;

    return ExpansionTile(
      title: Padding(
        padding: const EdgeInsets.only(left: 16.0),
        child: Text(
          task['cabecera'] ?? 'Sin título',
          style: TextStyle(
            fontSize: 18,
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: const Color(0xff2d3f69),
          ),
        ),
      ),
      children: [
        Padding(
          padding: const EdgeInsets.only(left: 30.0, top: 8.0, bottom: 8.0),
          child: Align(
            alignment: Alignment.centerLeft,
            child: GestureDetector(
              onTap: () async {
                if (taskId == null || userId == null) return;

                final result = await showDialog(
                  context: context,
                  builder: (BuildContext dialogContext) {
                    return AlertDialog(
                      title: Text(
                        'Completar tarea puntual',
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontWeight: FontWeight.bold,
                          color: Color(0xff2d3f69),
                        ),
                      ),
                      content: Column(
                        mainAxisSize: MainAxisSize.min,
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Wrap(
                            children: [
                              const Text(
                                'Alumno: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            children: [
                              const Text(
                                'Tarea: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${task['cabecera']}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            children: [
                              const Text(
                                'Descripción: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${task['cuerpo']}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                        ],
                      ),
                      actionsPadding: const EdgeInsets.symmetric(horizontal: 0.0, vertical: 8.0),
                      actions: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Padding(
                              padding: const EdgeInsets.only(left: 12.0),
                                child: ElevatedButton(
                                        onPressed: () async {
                                              final studentFullName = '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}'.trim();
                                              final itemTitle = task['cabecera'] ?? '';
                                              Navigator.of(dialogContext).pop({
                                                'action': 'request_accept',
                                                'taskId': taskId,
                                                'userId': userId,
                                                'itemTitle': itemTitle,
                                                'studentFullName': studentFullName,
                                              });
                                            },
                                    style: ElevatedButton.styleFrom(
                                      backgroundColor: const Color(0xff2d3f69),
                                    ),
                                    child: Text(
                                      'Aceptar',
                                      style: TextStyle(
                                        fontFamily: 'Poppins',
                                        color: Colors.white,
                                      ),
                                    ),
                                  ),
                            ),
                            TextButton(
                              onPressed: () {
                                Navigator.of(dialogContext).pop('reject');
                              },
                              child: Text(
                                'Rechazar',
                                style: TextStyle(fontFamily: 'Poppins'),
                              ),
                            ),
                          ]
                        )
                      ],
                    );
                  },
                );

                if (!mounted) return;

                if (result == 'reject') {
                  final studentFullName = '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}'.trim();
                  final sent = await _showRejectReasonDialog(context, taskId, userId, 'tarea puntual', task['cabecera'] ?? '', studentFullName);
                  if (sent == true && mounted) {
                    setState(() {
                      punctualTasks.removeWhere((t) => t['id'] == taskId);
                    });
                  }
                } else if (result is Map && result['action'] == 'request_accept') {
                  final String itemTitle = result['itemTitle'] ?? '';
                  final String studentFullName = result['studentFullName'] ?? '';
                  final confirm = await showDialog<bool>(
                    context: context,
                    builder: (confirmCtx) {
                      return AlertDialog(
                        title: Text(
                          'Confirmar',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontWeight: FontWeight.bold,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        content: Text(
                          '¿Está seguro de que desea completar la tarea puntual "$itemTitle" del alumno $studentFullName?',
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                        ),
                        actionsPadding: const EdgeInsets.fromLTRB(0.0, 8.0, 12.0, 8.0),
                        actionsAlignment: MainAxisAlignment.spaceBetween,
                        actions: [
                          Padding(
                            padding: const EdgeInsets.only(left: 8.0),
                            child: TextButton(
                              onPressed: () => Navigator.of(confirmCtx).pop(true),
                              style: TextButton.styleFrom(
                                backgroundColor: const Color(0xff2d3f69),
                                foregroundColor: Colors.white,
                              ),
                              child: Text('Confirmar'),
                            ),
                          ),
                          TextButton(
                            onPressed: () => Navigator.of(confirmCtx).pop(false),
                            child: Text('Cancelar', style: TextStyle(color: Colors.grey[700])),
                          ),
                        ],
                      );
                    },
                  );

                  if (confirm != true) return;

                  final success = await _completeOrRejectTask(result['taskId'], result['userId']);
                  if (success) {
                    await showDialog(
                      context: context,
                      builder: (succCtx) {
                        return AlertDialog(
                          title: Text(
                            'Éxito',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              fontFamily: 'Poppins',
                              fontWeight: FontWeight.bold,
                              color: Color(0xff2d3f69),
                            ),
                          ),
                          content: Text(
                            'La tarea puntual "$itemTitle" del alumno $studentFullName se ha completado correctamente.',
                            textAlign: TextAlign.center,
                            style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                          ),
                          actions: [
                            TextButton(
                              onPressed: () => Navigator.of(succCtx).pop(),
                              child: Text('Aceptar'),
                            ),
                          ],
                        );
                      },
                    );

                    if (mounted) {
                      setState(() {
                        punctualTasks.removeWhere((t) => t['id'] == result['taskId']);
                      });
                    }
                  } else {
                    await showDialog(
                      context: context,
                      builder: (errCtx) {
                        return AlertDialog(
                          title: Text('Error', style: TextStyle(fontFamily: 'Poppins', fontWeight: FontWeight.bold, color: Color(0xff2d3f69))),
                          content: Text('Error al completar la tarea puntual', style: TextStyle(fontFamily: 'Poppins')),
                          actions: [
                            TextButton(onPressed: () => Navigator.of(errCtx).pop(), child: Text('Aceptar')),
                          ],
                        );
                      },
                    );
                  }
                }
              },
              child: Text(
                '${profile?['nombre'] ?? ''} ${profile?['apellidos'] ?? ''}',
                style: TextStyle(
                  fontSize: 18,
                  fontFamily: 'Poppins',
                  color: Color(0xff2d3f69),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildEventExpansion(Map<String, dynamic> event) {
    final usersMap = (event['users'] is Map) ? (event['users'] as Map) : {};
    Map? firstUserProfile;
    if (usersMap.isNotEmpty) {
      try {
        final firstEntry = usersMap.entries.first.value;
        if (firstEntry is Map && firstEntry['profile'] is Map) firstUserProfile = firstEntry['profile'];
      } catch (_) {}
    }

    final int? eventId = event['id'] is int ? event['id'] : int.tryParse(event['id'].toString());
    final int? userId = firstUserProfile != null ? (firstUserProfile['id'] is int ? firstUserProfile['id'] : int.tryParse(firstUserProfile['id'].toString())) : null;

    return ExpansionTile(
      title: Padding(
        padding: const EdgeInsets.only(left: 16.0),
        child: Text(
          event['cabecera'] ?? 'Sin título',
          style: TextStyle(
            fontSize: 18,
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: const Color(0xff2d3f69),
          ),
        ),
      ),
      children: [
        Padding(
          padding: const EdgeInsets.only(left: 30.0, top: 8.0, bottom: 8.0),
          child: Align(
            alignment: Alignment.centerLeft,
            child: GestureDetector(
              onTap: () async {
                if (eventId == null || userId == null) return;

                final result = await showDialog(
                  context: context,
                  builder: (BuildContext dialogContext) {
                    return AlertDialog(
                      title: Text(
                        'Completar evento',
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontWeight: FontWeight.bold,
                          color: Color(0xff2d3f69),
                        ),
                      ),
                      content: Column(
                        mainAxisSize: MainAxisSize.min,
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Wrap(
                            children: [
                              const Text(
                                'Alumno: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${firstUserProfile?['nombre'] ?? ''} ${firstUserProfile?['apellidos'] ?? ''}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            children: [
                              const Text(
                                'Evento: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${event['cabecera']}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            children: [
                              const Text(
                                'Descripción: ',
                                style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black),
                              ),
                              Text(
                                '${event['cuerpo']}',
                                style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                              ),
                            ],
                          ),
                        ],
                      ),
                      actionsPadding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 8.0),
                      actions: [
                        Padding(
                          padding: const EdgeInsets.only(left: 12.0),
                          child: ElevatedButton(
                            onPressed: () async {
                              final studentFullName = '${firstUserProfile?['nombre'] ?? ''} ${firstUserProfile?['apellidos'] ?? ''}'.trim();
                              final itemTitle = event['cabecera'] ?? '';
                              final confirm = await showDialog<bool>(
                                context: dialogContext,
                                builder: (confirmCtx) {
                                  return AlertDialog(
                                    title: Text(
                                      'Confirmar',
                                      textAlign: TextAlign.center,
                                      style: TextStyle(
                                        fontFamily: 'Poppins',
                                        fontWeight: FontWeight.bold,
                                        color: Color(0xff2d3f69),
                                      ),
                                    ),
                                    content: Text(
                                      '¿Está seguro de que desea completar el evento "$itemTitle" del alumno $studentFullName?',
                                      textAlign: TextAlign.center,
                                      style: TextStyle(fontFamily: 'Poppins'),
                                    ),
                                    actionsPadding: const EdgeInsets.fromLTRB(0.0, 8.0, 12.0, 8.0),
                                    actionsAlignment: MainAxisAlignment.spaceBetween,
                                    actions: [
                                      Padding(
                                        padding: const EdgeInsets.only(left: 8.0),
                                        child: TextButton(
                                          onPressed: () => Navigator.of(confirmCtx).pop(true),
                                          style: TextButton.styleFrom(
                                            backgroundColor: const Color(0xff2d3f69),
                                            foregroundColor: Colors.white,
                                          ),
                                          child: Text('Confirmar'),
                                        ),
                                      ),
                                      TextButton(
                                        onPressed: () => Navigator.of(confirmCtx).pop(false),
                                        child: Text('Cancelar', style: TextStyle(color: Colors.grey[700])),
                                      ),
                                    ],
                                  );
                                },
                              );

                              if (confirm != true) return;

                              final success = await _completeOrRejectTask(eventId, userId);
                                    if (success) {
                                            await showDialog(
                                              context: dialogContext,
                                              builder: (succCtx) {
                                                return AlertDialog(
                                                  title: Text(
                                                    'Éxito',
                                                    textAlign: TextAlign.center,
                                                    style: TextStyle(
                                                      fontFamily: 'Poppins',
                                                      fontWeight: FontWeight.bold,
                                                      color: Color(0xff2d3f69),
                                                    ),
                                                  ),
                                                  content: Text(
                                                    'El evento "$itemTitle" del alumno $studentFullName se ha completado correctamente.',
                                                    textAlign: TextAlign.center,
                                                    style: TextStyle(fontFamily: 'Poppins'),
                                                  ),
                                                  actions: [
                                                    TextButton(
                                                      onPressed: () => Navigator.of(succCtx).pop(),
                                                      child: Text('Aceptar'),
                                                    ),
                                                  ],
                                                );
                                              },
                                            );
                                          } else {
                                            await showDialog(
                                              context: dialogContext,
                                              builder: (errCtx) {
                                                return AlertDialog(
                                                  title: Text('Error', style: TextStyle(fontFamily: 'Poppins', fontWeight: FontWeight.bold, color: Color(0xff2d3f69))),
                                                  content: Text('Error al completar el evento', style: TextStyle(fontFamily: 'Poppins')),
                                                  actions: [
                                                    TextButton(onPressed: () => Navigator.of(errCtx).pop(), child: Text('Aceptar')),
                                                  ],
                                                );
                                              },
                                            );
                                          }

                              Navigator.of(dialogContext).pop({'accept': success});
                            },
                            style: ElevatedButton.styleFrom(
                              backgroundColor: const Color(0xff2d3f69),
                            ),
                            child: Text(
                              'Aceptar',
                              style: TextStyle(
                                fontFamily: 'Poppins',
                                color: Colors.white,
                              ),
                            ),
                          ),
                        ),
                        TextButton(
                          onPressed: () {
                            Navigator.of(dialogContext).pop('reject');
                          },
                          child: Text(
                            'Rechazar',
                            style: TextStyle(fontFamily: 'Poppins'),
                          ),
                        ),
                      ],
                    );
                  },
                );

                if (!mounted) return;

                if (result == 'reject') {
                  final studentFullName = '${firstUserProfile?['nombre'] ?? ''} ${firstUserProfile?['apellidos'] ?? ''}'.trim();
                  final sent = await _showRejectReasonDialog(context, eventId, userId, 'evento', event['cabecera'] ?? '', studentFullName);
                  if (sent == true && mounted) {
                    setState(() {
                      events.removeWhere((t) => t['id'] == eventId);
                    });
                  }
                } else if (result is Map && result['action'] == 'request_accept') {
                  final String itemTitle = result['itemTitle'] ?? '';
                  final String studentFullName = result['studentFullName'] ?? '';
                  final confirm = await showDialog<bool>(
                    context: context,
                    builder: (confirmCtx) {
                      return AlertDialog(
                        title: Text(
                          'Confirmar',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontWeight: FontWeight.bold,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        content: Text(
                          '¿Está seguro de que desea completar el evento "$itemTitle" del alumno $studentFullName?',
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
                        ),
                        actionsPadding: const EdgeInsets.fromLTRB(0.0, 8.0, 12.0, 8.0),
                        actionsAlignment: MainAxisAlignment.spaceBetween,
                        actions: [
                          Padding(
                            padding: const EdgeInsets.only(left: 8.0),
                            child: TextButton(
                              onPressed: () => Navigator.of(confirmCtx).pop(true),
                              style: TextButton.styleFrom(
                                backgroundColor: const Color(0xff2d3f69),
                                foregroundColor: Colors.white,
                              ),
                              child: Text('Confirmar'),
                            ),
                          ),
                          TextButton(
                            onPressed: () => Navigator.of(confirmCtx).pop(false),
                            child: Text('Cancelar', style: TextStyle(color: Colors.grey[700])),
                          ),
                        ],
                      );
                    },
                  );

                  if (confirm != true) return;

                  final success = await _completeOrRejectTask(result['taskId'], result['userId']);
                  if (success) {
                    await showDialog(
                      context: context,
                      builder: (succCtx) {
                        return AlertDialog(
                          title: Text(
                            'Éxito',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              fontFamily: 'Poppins',
                              fontWeight: FontWeight.bold,
                              color: Color(0xff2d3f69),
                            ),
                          ),
                          content: Text(
                            'El evento "$itemTitle" del alumno $studentFullName se ha completado correctamente.',
                            textAlign: TextAlign.center,
                            style: TextStyle(fontFamily: 'Poppins'),
                          ),
                          actions: [
                            TextButton(
                              onPressed: () => Navigator.of(succCtx).pop(),
                              child: Text('Aceptar'),
                            ),
                          ],
                        );
                      },
                    );

                    if (mounted) {
                      setState(() {
                        events.removeWhere((t) => t['id'] == result['taskId']);
                      });
                    }
                  } else {
                    await showDialog(
                      context: context,
                      builder: (errCtx) {
                        return AlertDialog(
                          title: Text('Error', style: TextStyle(fontFamily: 'Poppins', fontWeight: FontWeight.bold, color: Color(0xff2d3f69))),
                          content: Text('Error al completar el evento', style: TextStyle(fontFamily: 'Poppins')),
                          actions: [
                            TextButton(onPressed: () => Navigator.of(errCtx).pop(), child: Text('Aceptar')),
                          ],
                        );
                      },
                    );
                  }
                }
              },
              child: Text(
                '${firstUserProfile?['nombre'] ?? ''} ${firstUserProfile?['apellidos'] ?? ''}',
                style: TextStyle(
                  fontSize: 18,
                  fontFamily: 'Poppins',
                  color: Color(0xff2d3f69),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Completar Tareas',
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
      ),
      body: isLoading
          ? Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: fetchTasks,
              child: ListView(
                padding: const EdgeInsets.symmetric(horizontal: 8.0),
                children: [
                  ExpansionTile(
                    title: const Text(
                      'Tareas',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                    children: normalTasks.isNotEmpty
                        ? normalTasks.map((task) => _buildTaskExpansion(task)).toList()
                        : [
                            ListTile(
                              title: Text(
                                'No hay tareas pendientes',
                                style: TextStyle(
                                  fontFamily: 'Poppins',
                                  fontStyle: FontStyle.italic,
                                ),
                                textAlign: TextAlign.center,
                              ),
                            ),
                          ],
                  ),
                  ExpansionTile(
                    title: const Text(
                      'Tareas Puntuales',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                    children: punctualTasks.isNotEmpty
                        ? punctualTasks
                            .map((task) => _buildPunctualTaskExpansion(task))
                            .toList()
                        : [
                            ListTile(
                              title: Text(
                                'No hay tareas puntuales pendientes',
                                style: TextStyle(
                                  fontFamily: 'Poppins',
                                  fontStyle: FontStyle.italic,
                                ),
                                textAlign: TextAlign.center,
                              ),
                            ),
                          ],
                  ),
                  ExpansionTile(
                    title: const Text(
                      'Eventos',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                    children: events.isNotEmpty
                        ? events
                            .map((event) => _buildEventExpansion(event))
                            .toList()
                        : [
                            ListTile(
                              title: Text(
                                'No hay eventos pendientes',
                                style: TextStyle(
                                  fontFamily: 'Poppins',
                                  fontStyle: FontStyle.italic,
                                ),
                                textAlign: TextAlign.center,
                              ),
                            ),
                          ],
                  ),
                ],
              ),
            ),
    );
  }
}
