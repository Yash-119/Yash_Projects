import javax.swing.*;
import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.List;

public class Main {
    private DBUtils dbUtils;
    private JFrame frame;
    private JTabbedPane tabbedPane;
    private JTextArea outputArea;

    public Main() {
        dbUtils = new DBUtils();
        initializeGUI();
    }

    private void initializeGUI() {
        frame = new JFrame("Journal Subscription System");
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setSize(600, 400);
        frame.setLayout(new BorderLayout());

        tabbedPane = new JTabbedPane();
        frame.add(tabbedPane, BorderLayout.CENTER);

        // Person Panel
        JPanel personPanel = createPersonPanel();
        tabbedPane.addTab("Person", personPanel);

        // Journal Panel
        JPanel journalPanel = createJournalPanel();
        tabbedPane.addTab("Journal", journalPanel);

        // Subscription Panel
        JPanel subscriptionPanel = createSubscriptionPanel();
        tabbedPane.addTab("Subscription", subscriptionPanel);

        // Output Area
        outputArea = new JTextArea(10, 50);
        outputArea.setEditable(false);
        frame.add(new JScrollPane(outputArea), BorderLayout.SOUTH);

        frame.setVisible(true);
    }

    private JPanel createPersonPanel() {
        JPanel panel = new JPanel(new GridLayout(6, 2));
        JTextField ssnField = new JTextField(15);
        JTextField nameField = new JTextField(15);
        JTextField addressField = new JTextField(15);
        JButton createButton = new JButton("Create");
        JButton readButton = new JButton("Read All");
        JButton updateButton = new JButton("Update");
        JButton deleteButton = new JButton("Delete");

        panel.add(new JLabel("SSN:"));
        panel.add(ssnField);
        panel.add(new JLabel("Name:"));
        panel.add(nameField);
        panel.add(new JLabel("Address:"));
        panel.add(addressField);
        panel.add(createButton);
        panel.add(readButton);
        panel.add(updateButton);
        panel.add(deleteButton);

        createButton.addActionListener(e -> {
            String ssn = ssnField.getText();
            String name = nameField.getText();
            String address = addressField.getText();
            dbUtils.createPerson(ssn, name, address);
            outputArea.append("Person created: " + ssn + "\n");
        });

        readButton.addActionListener(e -> {
            outputArea.setText("");
            List<String> persons = dbUtils.getAllPersons();
            for (String person : persons) {
                outputArea.append(person + "\n");
            }
        });

        updateButton.addActionListener(e -> {
            String ssn = ssnField.getText();
            String name = nameField.getText();
            String address = addressField.getText();
            dbUtils.updatePerson(ssn, name, address);
            outputArea.append("Person updated: " + ssn + "\n");
        });

        deleteButton.addActionListener(e -> {
            String ssn = ssnField.getText();
            dbUtils.deletePerson(ssn);
            outputArea.append("Person deleted: " + ssn + "\n");
        });

        return panel;
    }

    private JPanel createJournalPanel() {
        JPanel panel = new JPanel(new GridLayout(5, 2));
        JTextField isbnField = new JTextField(15);
        JTextField titleField = new JTextField(15);
        JButton createButton = new JButton("Create");
        JButton readButton = new JButton("Read All");
        JButton updateButton = new JButton("Update");
        JButton deleteButton = new JButton("Delete");

        panel.add(new JLabel("ISBN:"));
        panel.add(isbnField);
        panel.add(new JLabel("Title:"));
        panel.add(titleField);
        panel.add(createButton);
        panel.add(readButton);
        panel.add(updateButton);
        panel.add(deleteButton);

        createButton.addActionListener(e -> {
            String isbn = isbnField.getText();
            String title = titleField.getText();
            dbUtils.createJournal(isbn, title);
            outputArea.append("Journal created: " + isbn + "\n");
        });

        readButton.addActionListener(e -> {
            outputArea.setText("");
            List<String> journals = dbUtils.getAllJournals();
            for (String journal : journals) {
                outputArea.append(journal + "\n");
            }
        });

        updateButton.addActionListener(e -> {
            String isbn = isbnField.getText();
            String title = titleField.getText();
            dbUtils.updateJournal(isbn, title);
            outputArea.append("Journal updated: " + isbn + "\n");
        });

        deleteButton.addActionListener(e -> {
            String isbn = isbnField.getText();
            dbUtils.deleteJournal(isbn);
            outputArea.append("Journal deleted: " + isbn + "\n");
        });

        return panel;
    }

    private JPanel createSubscriptionPanel() {
        JPanel panel = new JPanel(new GridLayout(6, 2));
        JTextField ssnField = new JTextField(15);
        JTextField isbnField = new JTextField(15);
        JTextField initialDateField = new JTextField(15);
        JTextField terminationDateField = new JTextField(15);
        JButton createButton = new JButton("Create");
        JButton readButton = new JButton("Read All");
        JButton updateButton = new JButton("Update");
        JButton deleteButton = new JButton("Delete");

        panel.add(new JLabel("SSN:"));
        panel.add(ssnField);
        panel.add(new JLabel("Journal ISBN:"));
        panel.add(isbnField);
        panel.add(new JLabel("Initial Date (YYYY-MM-DD):"));
        panel.add(initialDateField);
        panel.add(new JLabel("Termination Date (YYYY-MM-DD):"));
        panel.add(terminationDateField);
        panel.add(createButton);
        panel.add(readButton);
        panel.add(updateButton);
        panel.add(deleteButton);

        createButton.addActionListener(e -> {
            String ssn = ssnField.getText();
            String isbn = isbnField.getText();
            String initialDate = initialDateField.getText();
            String terminationDate = terminationDateField.getText();
            dbUtils.createSubscription(ssn, isbn, initialDate, terminationDate);
            outputArea.append("Subscription created: " + ssn + ", " + isbn + "\n");
        });

        readButton.addActionListener(e -> {
            outputArea.setText("");
            List<String> subscriptions = dbUtils.getAllSubscriptions();
            for (String subscription : subscriptions) {
                outputArea.append(subscription + "\n");
            }
        });

        updateButton.addActionListener(e -> {
            String ssn = ssnField.getText();
            String isbn = isbnField.getText();
            String initialDate = initialDateField.getText();
            String terminationDate = terminationDateField.getText();
            dbUtils.updateSubscription(ssn, isbn, initialDate, terminationDate);
            outputArea.append("Subscription updated: " + ssn + ", " + isbn + "\n");
        });

        deleteButton.addActionListener(e -> {
            String ssn = ssnField.getText();
            String isbn = isbnField.getText();
            dbUtils.deleteSubscription(ssn, isbn);
            outputArea.append("Subscription deleted: " + ssn + ", " + isbn + "\n");
        });

        return panel;
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new Main());
    }
}