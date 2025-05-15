import 'package:flutter/material.dart';
import 'tareanormal/creartareas.dart'; // Importa la ventana CrearTareas
import 'eventos/crearevento.dart';
import 'tareapuntual/creartareapuntual.dart';


class CrearTipoTarea extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Crear Tarea/Evento',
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
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: <Widget>[
            _buildButton(context, 'Crear tarea asociada a un objetivo', CrearTareas()),
            SizedBox(height: 20),
            _buildButton(context, 'Crear tarea puntual', CrearTareaPuntual()), // Reemplaza con la clase correspondiente
            SizedBox(height: 20),
            _buildButton(context, 'Crear evento', CrearEvento()), // Cambia a la clase CrearEvento
          ],
        ),
      ),
    );
  }

  Widget _buildButton(BuildContext context, String text, Widget page) {
    return SizedBox(
      width: MediaQuery.of(context).size.width * 0.8, // Ajusta el ancho al 80% del ancho de la pantalla
      child: ElevatedButton(
        onPressed: () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (context) => page),
          );
        },
        style: ElevatedButton.styleFrom(
          backgroundColor: const Color(0xff2d3f69),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(17.0),
          ),
          minimumSize: Size(double.infinity, 50),
        ),
        child: Text(
          text,
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 15,
            color: const Color(0xffededed),
            fontWeight: FontWeight.w300,
          ),
        ),
      ),
    );
  }
}